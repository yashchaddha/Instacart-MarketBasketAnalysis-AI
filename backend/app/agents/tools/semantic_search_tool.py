"""Semantic search tool for vector RAG."""
import logging
from typing import Dict, Any, List, Optional
import psycopg2
from sentence_transformers import SentenceTransformer
from app.models.schemas import ToolResult
from app.database import db_manager
from app.config import settings

logger = logging.getLogger(__name__)


class SemanticSearchTool:
    """Tool for semantic product search using PostgreSQL pgvector."""
    
    def __init__(self):
        self.db = db_manager
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def search_similar_products(self, query: str, limit: int = 10) -> ToolResult:
        """Search for semantically similar products using PostgreSQL pgvector.
        
        Args:
            query: Natural language search query
            limit: Maximum number of results
        
        Returns:
            ToolResult with search results
        """
        try:
            logger.info(f"[SEMANTIC_SEARCH] Searching for: '{query}'")
            
            # Generate query embedding
            query_embedding = self.model.encode([query], show_progress_bar=False)[0]
            embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"
            
            # Search using cosine similarity in PostgreSQL
            conn = psycopg2.connect(settings.DATABASE_URL)
            cur = conn.cursor()
            
            search_query = """
                SELECT 
                    pe.product_id,
                    p.product_name,
                    p.aisle,
                    p.department,
                    1 - (pe.embedding <=> %s::vector) as similarity_score
                FROM product_embeddings pe
                JOIN products p ON p.product_id = pe.product_id
                ORDER BY pe.embedding <=> %s::vector
                LIMIT %s
            """
            
            cur.execute(search_query, (embedding_str, embedding_str, limit))
            
            results = []
            for row in cur.fetchall():
                results.append({
                    "product_id": row[0],
                    "product_name": row[1],
                    "aisle": row[2],
                    "department": row[3],
                    "similarity_score": round(row[4], 4) if row[4] else 0
                })
            
            cur.close()
            conn.close()
            
            logger.info(f"[SEMANTIC_SEARCH] Found {len(results)} similar products")
            
            # Enhance with purchase statistics
            enhanced_results = self._enhance_with_stats(results)
            
            return ToolResult(
                tool_name="semantic_search_tool",
                success=True,
                data=enhanced_results,
                metadata={
                    "query": query,
                    "result_count": len(enhanced_results),
                    "search_type": "semantic"
                }
            )
            
        except Exception as e:
            logger.error(f"[SEMANTIC_SEARCH] Search failed: {e}")
            return ToolResult(
                tool_name="semantic_search_tool",
                success=False,
                data=None,
                error=str(e)
            )
    
    def search_by_category(self, category: str, limit: int = 10) -> ToolResult:
        """Search products in a specific category.
        
        Args:
            category: Category name (e.g., "produce", "dairy", "beverages")
            limit: Maximum results
        
        Returns:
            ToolResult with category products
        """
        try:
            logger.info(f"[SEMANTIC_SEARCH] Category search for: '{category}'")
            
            # Generate category embedding
            query_embedding = self.model.encode([category], show_progress_bar=False)[0]
            embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"
            
            # Search using similarity
            conn = psycopg2.connect(settings.DATABASE_URL)
            cur = conn.cursor()
            
            search_query = """
                SELECT 
                    pe.product_id,
                    p.product_name,
                    p.aisle,
                    p.department,
                    1 - (pe.embedding <=> %s::vector) as similarity_score
                FROM product_embeddings pe
                JOIN products p ON p.product_id = pe.product_id
                ORDER BY pe.embedding <=> %s::vector
                LIMIT %s
            """
            
            cur.execute(search_query, (embedding_str, embedding_str, limit))
            
            results = []
            for row in cur.fetchall():
                results.append({
                    "product_id": row[0],
                    "product_name": row[1],
                    "aisle": row[2],
                    "department": row[3],
                    "similarity_score": round(row[4], 4) if row[4] else 0
                })
            
            cur.close()
            conn.close()
            
            logger.info(f"[SEMANTIC_SEARCH] Found {len(results)} products in category")
            
            enhanced_results = self._enhance_with_stats(results)
            
            return ToolResult(
                tool_name="semantic_search_tool",
                success=True,
                data=enhanced_results,
                metadata={
                    "category": category,
                    "result_count": len(enhanced_results),
                    "search_type": "category"
                }
            )
            
        except Exception as e:
            logger.error(f"[SEMANTIC_SEARCH] Category search failed: {e}")
            return ToolResult(
                tool_name="semantic_search_tool",
                success=False,
                data=None,
                error=str(e)
            )
    
    def _enhance_with_stats(self, products: List[Dict]) -> List[Dict]:
        """Enhance search results with purchase statistics from database.
        
        Args:
            products: List of product search results
        
        Returns:
            Enhanced products with statistics
        """
        try:
            if not products:
                return products
            
            # Get product IDs
            product_ids = [p["product_id"] for p in products if p.get("product_id")]
            
            if not product_ids:
                return products
            
            # Query for purchase statistics
            query = f"""
                SELECT 
                    product_id,
                    product_name,
                    COUNT(*) as purchase_count,
                    COUNT(DISTINCT order_id) as unique_orders,
                    ROUND(100.0 * SUM(reordered) / COUNT(*), 2) as reorder_rate
                FROM order_products_prior
                WHERE product_id IN ({','.join(map(str, product_ids))})
                GROUP BY product_id, product_name
            """
            
            stats = self.db.execute_query(query)
            stats_dict = {s["product_id"]: s for s in stats}
            
            # Enhance products with stats
            enhanced = []
            for product in products:
                pid = product.get("product_id")
                if pid and pid in stats_dict:
                    product.update(stats_dict[pid])
                enhanced.append(product)
            
            # Sort by purchase count
            enhanced.sort(key=lambda x: x.get("purchase_count", 0), reverse=True)
            
            return enhanced
            
        except Exception as e:
            logger.warning(f"Failed to enhance with stats: {e}")
            return products
    
    def search_products_like(self, product_name: str, limit: int = 10) -> ToolResult:
        """Find products similar to a given product.
        
        Args:
            product_name: Name of the reference product
            limit: Number of similar products to find
        
        Returns:
            ToolResult with similar products
        """
        return self.search_similar_products(f"products similar to {product_name}", limit)
    
    def search_by_description(self, description: str, limit: int = 10) -> ToolResult:
        """Search products by natural language description.
        
        Args:
            description: Natural language description (e.g., "organic breakfast foods")
            limit: Maximum results
        
        Returns:
            ToolResult with matching products
        """
        return self.search_similar_products(description, limit)
    
    def get_vector_store_stats(self) -> ToolResult:
        """Get statistics about the vector store.
        
        Returns:
            ToolResult with vector store statistics
        """
        try:
            conn = psycopg2.connect(settings.DATABASE_URL)
            cur = conn.cursor()
            
            # Get count of embeddings
            cur.execute("SELECT COUNT(*) FROM product_embeddings")
            count = cur.fetchone()[0]
            
            # Get sample of departments
            cur.execute("SELECT DISTINCT department FROM product_embeddings LIMIT 10")
            departments = [row[0] for row in cur.fetchall()]
            
            cur.close()
            conn.close()
            
            stats = {
                "total_products": count,
                "departments": departments,
                "status": "ready" if count > 0 else "empty"
            }
            
            return ToolResult(
                tool_name="semantic_search_tool",
                success=True,
                data=stats,
                metadata={"info_type": "vector_store_stats"}
            )
        except Exception as e:
            logger.error(f"[SEMANTIC_SEARCH] Failed to get stats: {e}")
            return ToolResult(
                tool_name="semantic_search_tool",
                success=False,
                data=None,
                error=str(e)
            )


# Global semantic search tool instance
semantic_search_tool = SemanticSearchTool()

