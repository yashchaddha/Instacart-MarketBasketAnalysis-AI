"""Semantic search tool for vector RAG."""
import logging
from typing import Dict, Any, List, Optional
from app.services.embedding_service import embedding_service
from app.models.schemas import ToolResult
from app.database import db_manager

logger = logging.getLogger(__name__)


class SemanticSearchTool:
    """Tool for semantic product search using embeddings."""
    
    def __init__(self):
        self.embedding_service = embedding_service
        self.db = db_manager
    
    def search_similar_products(self, query: str, limit: int = 10) -> ToolResult:
        """Search for semantically similar products.
        
        Args:
            query: Natural language search query
            limit: Maximum number of results
        
        Returns:
            ToolResult with search results
        """
        try:
            logger.info(f"Semantic search for: '{query}'")
            
            # Perform semantic search
            results = self.embedding_service.search_similar_products(
                query=query,
                top_k=limit
            )
            
            # Optionally enhance with stats from database
            enhanced_results = self._enhance_with_stats(results)
            
            return ToolResult(
                tool_name="semantic_search_tool",
                success=True,
                data=enhanced_results,
                metadata={
                    "query": query,
                    "result_count": len(results),
                    "search_type": "semantic"
                }
            )
            
        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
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
            logger.info(f"Category search for: '{category}'")
            
            results = self.embedding_service.search_by_category(
                category=category,
                top_k=limit
            )
            
            enhanced_results = self._enhance_with_stats(results)
            
            return ToolResult(
                tool_name="semantic_search_tool",
                success=True,
                data=enhanced_results,
                metadata={
                    "category": category,
                    "result_count": len(results),
                    "search_type": "category"
                }
            )
            
        except Exception as e:
            logger.error(f"Category search failed: {e}")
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
            stats = self.embedding_service.get_collection_stats()
            
            return ToolResult(
                tool_name="semantic_search_tool",
                success=True,
                data=stats,
                metadata={"info_type": "vector_store_stats"}
            )
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return ToolResult(
                tool_name="semantic_search_tool",
                success=False,
                data=None,
                error=str(e)
            )


# Global semantic search tool instance
semantic_search_tool = SemanticSearchTool()

