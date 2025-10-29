"""Embedding service for product embeddings and semantic search."""
import logging
import os
from typing import List, Dict, Optional, Tuple
from pathlib import Path

from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.config import settings
from app.database import db_manager

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for managing product embeddings and semantic search."""
    
    def __init__(self):
        """Initialize embedding service with OpenAI embeddings."""
        try:
            self.embeddings = OpenAIEmbeddings(
                model="text-embedding-3-small",
                openai_api_key=settings.OPENAI_API_KEY
            )
            
            # Path for ChromaDB persistence
            persist_directory = Path(__file__).parent.parent.parent / "chroma_db"
            persist_directory.mkdir(exist_ok=True)
            
            # Initialize vector store
            self.vector_store = Chroma(
                persist_directory=str(persist_directory),
                embedding_function=self.embeddings,
                collection_name="instacart_products"
            )
            
            logger.info(f"Embedding service initialized with ChromaDB at {persist_directory}")
            
        except Exception as e:
            logger.error(f"Failed to initialize embedding service: {e}")
            raise
    
    def create_product_document(self, product: Dict) -> Document:
        """Create a LangChain document from product data.
        
        Args:
            product: Product dictionary with keys: product_id, product_name, 
                    aisle, department, etc.
        
        Returns:
            Document object with text and metadata
        """
        # Create rich text representation for better embeddings
        text = f"{product.get('product_name', '')} - {product.get('aisle', '')} - {product.get('department', '')}"
        
        # Extract metadata
        metadata = {
            "product_id": product.get("product_id"),
            "product_name": product.get("product_name"),
            "aisle": product.get("aisle"),
            "department": product.get("department"),
            "aisle_id": product.get("aisle_id"),
            "department_id": product.get("department_id"),
            "text_for_search": text
        }
        
        return Document(
            page_content=text,
            metadata=metadata
        )
    
    def add_products_to_vector_store(self, products: List[Dict], batch_size: int = 100):
        """Add products to the vector store in batches.
        
        Args:
            products: List of product dictionaries
            batch_size: Number of products to process at once
        """
        try:
            total = len(products)
            logger.info(f"Adding {total} products to vector store...")
            
            # Convert products to documents
            documents = [self.create_product_document(p) for p in products]
            
            # Add in batches
            for i in range(0, len(documents), batch_size):
                batch = documents[i:i + batch_size]
                self.vector_store.add_documents(batch)
                logger.info(f"Processed {min(i + batch_size, total)}/{total} products")
            
            # Persist the vector store
            self.vector_store.persist()
            logger.info("Successfully added all products to vector store")
            
        except Exception as e:
            logger.error(f"Failed to add products to vector store: {e}")
            raise
    
    def search_similar_products(self, query: str, top_k: int = 10, filters: Optional[Dict] = None) -> List[Dict]:
        """Search for similar products using semantic search.
        
        Args:
            query: Search query (e.g., "organic coffee")
            top_k: Number of results to return
            filters: Optional metadata filters (e.g., {"department": "beverages"})
        
        Returns:
            List of similar products with metadata
        """
        try:
            logger.info(f"Searching for products similar to: '{query}'")
            
            # Perform similarity search
            results = self.vector_store.similarity_search_with_score(
                query,
                k=top_k,
                filter=filters
            )
            
            # Format results
            formatted_results = []
            for doc, score in results:
                result = {
                    "product_name": doc.metadata.get("product_name"),
                    "aisle": doc.metadata.get("aisle"),
                    "department": doc.metadata.get("department"),
                    "product_id": doc.metadata.get("product_id"),
                    "similarity_score": round(1 - score, 4),  # Convert distance to similarity
                    "score": float(score)
                }
                formatted_results.append(result)
            
            logger.info(f"Found {len(formatted_results)} similar products")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            return []
    
    def search_by_category(self, category: str, top_k: int = 10) -> List[Dict]:
        """Search products by category/department.
        
        Args:
            category: Category name (e.g., "produce", "dairy")
            top_k: Number of results
        
        Returns:
            List of products in that category
        """
        return self.search_similar_products(
            query=category,
            top_k=top_k
        )
    
    def get_collection_stats(self) -> Dict:
        """Get statistics about the vector store."""
        try:
            count = self.vector_store._collection.count()
            return {
                "total_products": count,
                "collection_name": "instacart_products",
                "status": "ready" if count > 0 else "empty"
            }
        except Exception as e:
            logger.error(f"Failed to get collection stats: {e}")
            return {"status": "error", "error": str(e)}
    
    def clear_vector_store(self):
        """Clear all products from the vector store."""
        try:
            # Delete and recreate collection
            self.vector_store.delete_collection()
            self.vector_store = Chroma(
                embedding_function=self.embeddings,
                collection_name="instacart_products",
                persist_directory=str(Path(__file__).parent.parent.parent / "chroma_db")
            )
            logger.info("Vector store cleared")
        except Exception as e:
            logger.error(f"Failed to clear vector store: {e}")


# Global embedding service instance
embedding_service = EmbeddingService()

