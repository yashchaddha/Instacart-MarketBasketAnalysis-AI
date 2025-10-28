import os
import sys
from pathlib import Path
import argparse
import textwrap
import time
import logging

import psycopg2
from psycopg2.extras import execute_batch
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_CLEAN_DIR = PROJECT_ROOT / "data" / "clean"


SCHEMAS_SQL = textwrap.dedent(
    """
    -- Ensure tables exist with expected schemas. Using IF NOT EXISTS for idempotency.

    CREATE TABLE IF NOT EXISTS aisles (
        aisle_id INTEGER PRIMARY KEY,
        aisle TEXT
    );

    CREATE TABLE IF NOT EXISTS departments (
        department_id INTEGER PRIMARY KEY,
        department TEXT
    );

    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY,
        product_name TEXT,
        aisle_id INTEGER REFERENCES aisles(aisle_id),
        department_id INTEGER REFERENCES departments(department_id),
        aisle TEXT,
        department TEXT
    );

    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY,
        user_id INTEGER,
        eval_set TEXT,
        order_number INTEGER,
        order_dow INTEGER,
        order_hour_of_day INTEGER,
        days_since_prior_order DOUBLE PRECISION
    );

    -- Enriched prior order products (includes product and order/user context if present in CSV)
    CREATE TABLE IF NOT EXISTS order_products_prior (
        order_id INTEGER,
        product_id INTEGER,
        add_to_cart_order INTEGER,
        reordered INTEGER,
        product_name TEXT,
        aisle_id INTEGER,
        department_id INTEGER,
        aisle TEXT,
        department TEXT,
        user_id INTEGER,
        eval_set TEXT,
        order_number INTEGER,
        order_dow INTEGER,
        order_hour_of_day INTEGER,
        days_since_prior_order DOUBLE PRECISION
    );
    """
).strip()


COPY_TEMPLATES = {
    "aisles": "COPY aisles (aisle_id, aisle) FROM STDIN WITH (FORMAT csv, HEADER true);",
    "departments": "COPY departments (department_id, department) FROM STDIN WITH (FORMAT csv, HEADER true);",
    "products": "COPY products (product_id, product_name, aisle_id, department_id, aisle, department) FROM STDIN WITH (FORMAT csv, HEADER true);",
    "orders": (
        "COPY orders (order_id, user_id, eval_set, order_number, order_dow, order_hour_of_day, days_since_prior_order) "
        "FROM STDIN WITH (FORMAT csv, HEADER true);"
    ),
    # The prior file may include only the 4 canonical columns or the enriched set. We'll attempt enriched first,
    # and if it fails on first rows, we fall back to the canonical 4-column layout.
}


def get_file_size(path: Path) -> int:
    """Get file size in bytes."""
    return path.stat().st_size


def count_csv_rows(path: Path) -> int:
    """Count rows in CSV file."""
    with path.open("r", encoding="utf-8") as f:
        return sum(1 for _ in f) - 1  # Subtract header


def copy_file(cur, table_name: str, csv_path: Path, copy_sql: str):
    start_time = time.time()
    file_size_mb = get_file_size(csv_path) / (1024 * 1024)
    logger.info(f"Starting to load {table_name} from {csv_path.name} ({file_size_mb:.2f} MB)")
    
    with csv_path.open("r", encoding="utf-8") as f:
        cur.copy_expert(copy_sql, f)
    
    elapsed = time.time() - start_time
    logger.info(f"✓ Completed loading {table_name} in {elapsed:.2f} seconds ({file_size_mb/elapsed:.2f} MB/s)")


def check_row_count(conn_or_cur, table_name: str) -> int:
    """Get current row count from table."""
    if hasattr(conn_or_cur, 'execute'):
        # It's a cursor
        cur = conn_or_cur
    else:
        # It's a connection
        cur = conn_or_cur.cursor()
    
    cur.execute(f"SELECT COUNT(*) FROM {table_name};")
    result = cur.fetchone()[0]
    
    if hasattr(conn_or_cur, 'execute'):
        cur.close()
    
    return result


def try_load_order_products_prior(conn, monitor_dsn: str, csv_path: Path):
    enriched_copy = textwrap.dedent(
        """
        COPY order_products_prior (
            order_id,
            product_id,
            add_to_cart_order,
            reordered,
            product_name,
            aisle_id,
            department_id,
            aisle,
            department,
            user_id,
            eval_set,
            order_number,
            order_dow,
            order_hour_of_day,
            days_since_prior_order
        ) FROM STDIN WITH (FORMAT csv, HEADER true);
        """
    ).strip()

    # Count rows before loading
    initial_rows = check_row_count(conn, "order_products_prior")
    logger.info(f"Initial row count in order_products_prior: {initial_rows:,}")
    
    start_time = time.time()
    file_size_mb = get_file_size(csv_path) / (1024 * 1024)
    logger.info(f"Starting to load order_products_prior from {csv_path.name} ({file_size_mb:.2f} MB)")
    
    import threading
    stop_monitoring = threading.Event()
    monitor_conn = psycopg2.connect(monitor_dsn)
    
    def monitor_progress():
        logger.info("🔍 Monitoring thread started")
        last_count = initial_rows
        check_count = 0
        try:
            while not stop_monitoring.is_set():
                time.sleep(5)  # Check every 5 seconds
                check_count += 1
                try:
                    logger.debug(f"Checking row count (attempt #{check_count})...")
                    current_rows = check_row_count(monitor_conn, "order_products_prior")
                    new_rows = current_rows - last_count
                    elapsed = time.time() - start_time
                    logger.info(f"⏳ Progress check #{check_count}: {current_rows:,} rows loaded (+{new_rows:,} since last check, elapsed: {elapsed:.1f}s)")
                    last_count = current_rows
                except Exception as e:
                    logger.warning(f"❌ Monitoring error on check #{check_count}: {e}")
        finally:
            monitor_conn.close()
            logger.debug("Monitoring thread ended")
    
    monitor_thread = threading.Thread(target=monitor_progress, daemon=True)
    monitor_thread.start()
    logger.info("📊 Started progress monitoring thread")
    
    try:
        with conn.cursor() as cur:
            with csv_path.open("r", encoding="utf-8") as f:
                cur.copy_expert(enriched_copy, f)
        
        stop_monitoring.set()
        final_rows = check_row_count(conn, "order_products_prior")
        elapsed = time.time() - start_time
        logger.info(f"✓ Completed loading order_products_prior (enriched) in {elapsed:.2f} seconds")
        logger.info(f"✓ Final row count: {final_rows:,} | Loaded: {final_rows - initial_rows:,} rows")
        return "enriched"
    except Exception as e:
        stop_monitoring.set()
        logger.warning(f"Load failed: {e}")
        raise


def ensure_schemas(conn):
    with conn.cursor() as cur:
        cur.execute(SCHEMAS_SQL)


def truncate_tables(conn, tables):
    if not tables:
        return
    with conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE " + ", ".join(tables) + ";")


def get_connection():
    load_dotenv()
    dsn = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URI") or os.getenv("POSTGRES_URL")
    if not dsn:
        raise RuntimeError("Database connection string not found. Set DATABASE_URL in your .env")
    return psycopg2.connect(dsn), dsn


def main():
    parser = argparse.ArgumentParser(description="Ingest cleaned Instacart CSVs into PostgreSQL")
    parser.add_argument("--data-dir", type=str, default=str(DATA_CLEAN_DIR), help="Directory containing *_clean.csv files")
    parser.add_argument("--no-truncate", action="store_true", help="Do not truncate tables before loading")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    if not data_dir.exists():
        print(f"Data directory not found: {data_dir}")
        sys.exit(1)

    files = {
        "aisles": data_dir / "aisles_clean.csv",
        "departments": data_dir / "departments_clean.csv",
        "products": data_dir / "products_clean.csv",
        "orders": data_dir / "orders_clean.csv",
        "order_products_prior": data_dir / "order_products_prior_clean.csv",
    }

    missing = [k for k, p in files.items() if not p.exists()]
    if missing:
        print(f"Missing files: {', '.join(missing)}")
        sys.exit(1)

    conn, dsn = get_connection()
    try:
        conn.autocommit = False
        ensure_schemas(conn)

        if not args.no_truncate:
            truncate_tables(conn, [
                "order_products_prior",
                "orders",
                "products",
                "aisles",
                "departments",
            ])

        with conn.cursor() as cur:
            # Load small dimension tables first
            logger.info("=" * 60)
            logger.info("Starting data ingestion")
            logger.info("=" * 60)
            
            copy_file(cur, "aisles", files["aisles"], COPY_TEMPLATES["aisles"])

            copy_file(cur, "departments", files["departments"], COPY_TEMPLATES["departments"])

            copy_file(cur, "products", files["products"], COPY_TEMPLATES["products"])

            copy_file(cur, "orders", files["orders"], COPY_TEMPLATES["orders"])

        # Load the large fact table separately with fallback logic
        logger.info("=" * 60)
        variant = try_load_order_products_prior(conn, dsn, files["order_products_prior"])
        logger.info(f"Loaded order_products_prior as {variant} schema")

        conn.commit()
        logger.info("=" * 60)
        logger.info("✓ Ingestion completed successfully!")
        logger.info("=" * 60)
    except Exception as e:
        conn.rollback()
        logger.error(f"✗ Ingestion failed: {e}", exc_info=True)
        sys.exit(2)
    finally:
        conn.close()


if __name__ == "__main__":
    main()


