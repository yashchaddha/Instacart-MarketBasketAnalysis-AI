#!/usr/bin/env python3
"""
Script to generate embeddings for products and store in PostgreSQL with pgvector.
"""
import sys
import logging
from pathlib import Path
import psycopg2
from psycopg2.extras import execute_batch
import numpy as np

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import settings
from app.database import db_manager
from sentence_transformers import SentenceTransformer

# Create embeddings directory if it doesn't exist
import os
os.environ['SENTENCE_TRANSFORMERS_HOME'] = str(Path(__file__).parent / 'models')
Path(os.environ['SENTENCE_TRANSFORMERS_HOME']).mkdir(exist_ok=True, parents=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Limit how many products to embed to stay within DB size constraints
MAX_PRODUCTS = int(os.getenv('EMBED_MAX_PRODUCTS', '10000'))


def create_embeddings_table():
    """Create a slim embeddings table (id + vector only)."""
    try:
        conn = psycopg2.connect(settings.DATABASE_URL)
        cur = conn.cursor()
        
        # Drop any old wide table to save space
        cur.execute("DROP TABLE IF EXISTS product_embeddings CASCADE;")
        
        # Create slim table (384 dimensions for all-MiniLM-L6-v2)
        cur.execute("""
            CREATE TABLE product_embeddings (
                product_id INTEGER PRIMARY KEY,
                embedding vector(384),
                created_at TIMESTAMP DEFAULT NOW(),
                CONSTRAINT fk_product 
                    FOREIGN KEY (product_id) 
                    REFERENCES products(product_id) 
                    ON DELETE CASCADE
            );
        """)
        
        conn.commit()
        logger.info("✓ Embeddings table created/verified")
        
        # Table is freshly created; no truncation needed
        
        cur.close()
        conn.close()
        
    except Exception as e:
        logger.error(f"Failed to create embeddings table: {e}")
        raise


def load_products():
    """Load all products from the database."""
    try:
        logger.info("Loading products from database (popular first)...")
        
        query = f"""
            SELECT 
                p.product_id,
                p.product_name,
                p.aisle_id,
                p.department_id,
                p.aisle,
                p.department,
                COUNT(opp.product_id) AS purchase_count
            FROM products p
            LEFT JOIN order_products_prior opp ON opp.product_id = p.product_id
            GROUP BY p.product_id, p.product_name, p.aisle_id, p.department_id, p.aisle, p.department
            ORDER BY purchase_count DESC NULLS LAST
            LIMIT {MAX_PRODUCTS}
        """
        
        products = db_manager.execute_query(query)
        logger.info(f"Loaded {len(products)} products from database")
        
        return products
        
    except Exception as e:
        logger.error(f"Failed to load products: {e}")
        raise

def create_similarity_index():
    """Create the IVFFLAT index after data is inserted to reduce write overhead."""
    try:
        conn = psycopg2.connect(settings.DATABASE_URL)
        cur = conn.cursor()
        cur.execute("""
            CREATE INDEX IF NOT EXISTS product_embeddings_idx 
            ON product_embeddings 
            USING ivfflat (embedding vector_cosine_ops)
            WITH (lists = 10);
        """)
        conn.commit()
        cur.close()
        conn.close()
        logger.info("✓ Similarity index created")
    except Exception as e:
        logger.error(f"Failed to create similarity index: {e}")


def generate_and_store_embeddings(products):
    """Generate embeddings and store in PostgreSQL."""
    try:
        logger.info("Initializing sentence-transformers model...")
        model = SentenceTransformer('all-MiniLM-L6-v2')
        logger.info("✓ Model loaded successfully")
        
        logger.info("Starting embedding generation...")
        
        conn = psycopg2.connect(settings.DATABASE_URL)
        cur = conn.cursor()
        
        batch_size = 100
        total = len(products)
        
        logger.info(f"Processing {total} products in batches of {batch_size}")
        
        for i in range(0, total, batch_size):
            batch = products[i:i + batch_size]
            logger.info(f"Processing batch {i//batch_size + 1} ({i+1}-{min(i+batch_size, total)} of {total})")
            
            # Prepare text for embedding
            texts = []
            for product in batch:
                text = f"{product['product_name']} - {product.get('aisle', '')} - {product.get('department', '')}"
                texts.append(text)
            
            # Generate embeddings
            try:
                embedding_vectors = model.encode(texts, show_progress_bar=False)
            except Exception as e:
                logger.error(f"Failed to generate embeddings for batch: {e}")
                continue
            
            # Prepare data for insertion
            rows = []
            for j, product in enumerate(batch):
                embedding_str = "[" + ",".join(map(str, embedding_vectors[j])) + "]"
                rows.append((
                    product['product_id'],
                    embedding_str
                ))
            
            # Batch insert using execute_batch for better performance
            try:
                execute_batch(cur, """
                    INSERT INTO product_embeddings (product_id, embedding)
                    VALUES (%s, %s::vector)
                    ON CONFLICT (product_id) DO UPDATE 
                    SET embedding = EXCLUDED.embedding
                """, rows, page_size=100)
                
                conn.commit()
                logger.info(f"✓ Inserted batch {i//batch_size + 1}")
                
            except Exception as e:
                logger.error(f"Failed to insert batch: {e}")
                conn.rollback()
        
        cur.close()
        conn.close()
        
        logger.info("✓ Embedding generation completed!")
        
    except Exception as e:
        logger.error(f"Failed to generate embeddings: {e}")
        raise


def verify_embeddings():
    """Verify embeddings were stored correctly."""
    try:
        conn = psycopg2.connect(settings.DATABASE_URL)
        cur = conn.cursor()
        
        cur.execute("SELECT COUNT(*) FROM product_embeddings")
        count = cur.fetchone()[0]
        
        logger.info(f"✓ Verified: {count} embeddings stored in database")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        logger.error(f"Failed to verify embeddings: {e}")


def main():
    """Main function to generate embeddings."""
    try:
        logger.info("=" * 60)
        logger.info("PostgreSQL Vector Embedding Generation")
        logger.info("=" * 60)
        
        # Step 1: Create embeddings table
        create_embeddings_table()
        
        # Step 2: Load products from database
        products = load_products()
        
        if not products:
            logger.warning("No products found in database!")
            return
        
        # Step 3: Generate and store embeddings
        generate_and_store_embeddings(products)
        
        # Step 4: Create index after inserts
        create_similarity_index()
        
        # Step 5: Verify embeddings
        verify_embeddings()
        
        logger.info("=" * 60)
        logger.info("✓ Embedding generation completed successfully!")
        logger.info("=" * 60)
        logger.info("\nYou can now use semantic search with queries like:")
        logger.info("  - 'Find products similar to coffee'")
        logger.info("  - 'Show me breakfast products'")
        logger.info("  - 'What products are in beverages?'")
        
    except Exception as e:
        logger.error(f"✗ Embedding generation failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

