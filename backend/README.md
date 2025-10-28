Ingestion for Instacart MBA datasets
====================================

Prerequisites
-------------
- Python 3.9+
- PostgreSQL accessible via connection string in `.env`

Environment
-----------
Create `.env` at project root (next to `data/`), containing one of:

```
DATABASE_URL=postgresql://user:pass@host:5432/dbname
# or
POSTGRES_URL=postgresql://...
# or
POSTGRES_URI=postgresql://...
```

Install dependencies
--------------------

```bash
pip install -r backend/requirements.txt
```

Run ingestion
-------------

```bash
python backend/ingest.py --data-dir data/clean
```

Flags
-----
- `--data-dir`: directory containing `*_clean.csv` files (default: `data/clean`)
- `--no-truncate`: do not truncate tables before loading

Notes
-----
- The script creates tables if they don't exist.
- Loads `aisles`, `departments`, `products`, `orders` first, then `order_products_prior`.
- `order_products_prior` loader auto-detects enriched vs canonical 4-column schema and falls back accordingly.

