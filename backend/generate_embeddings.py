#!/usr/bin/env python3
"""
Script to generate embeddings for products and populate the vector store.
This should be run once to populate the semantic search index.
"""
import sys
import logging
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.embedding_service import embedding_service
from app.database import db_manager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_products():
    """Load all products from the database."""
    try:
        logger.info("Loading products from database...")
        
        query = """
            SELECT 
                product_id,
                product_name,
                aisle_id,
                department_id,
                aisle,
                department
            FROM products
            ORDER BY product_id
        """
        
        products = db_manager.execute_query(query)
        logger.info(f"Loaded {len(products)} products from database")
        
        return products
        
    except Exception as e:
        logger.error(f"Failed to load products: {e}")
        raise


def generate_embeddings(products):
    """Generate and store embeddings for products."""
    try:
        logger.info("Starting embedding generation...")
        
        # Clear existing vector store
        logger.info("Clearing existing vector store...")
        embedding_service.clear_vector_store()
        
        # Add products in batches to avoid memory issues
        batch_size = 100
        total = len(products)
        
        logger.info(f"Processing {total} products in batches of {batch_size}")
        
        for i in range(0, total, batch_size):
            batch = products[i:i + batch_size]
            logger.info(f"Processing batch {i//batch_size + 1} ({i+1}-{min(i+batch_size, total)} of {total})")
            
            embedding_service.add_products_to_vector_store(batch, batch_size=len(batch))
        
        logger.info("✓ Embedding generation completed!")
        
        # Get stats
        stats = embedding_service.get_collection_stats()
        logger.info(f"Vector store now contains {stats.get('total_products', 0)} products")
        
    except Exception as e:
        logger.error(f"Failed to generate embeddings: {e}")
        raise


def main():
    """Main function to generate embeddings."""
    try:
        logger.info("=" * 60)
        logger.info("Product Embedding Generation")
        logger.info("=" * 60)
        
        # Step 1: Load products from database
        products = load_products()
        
        if not products:
            logger.warning("No products found in database!")
            return
        
        # Step 2: Generate embeddings
        generate_embeddings(products)
        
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

