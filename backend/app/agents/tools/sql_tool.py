"""SQL execution tool for querying the database."""
import logging
from typing import Dict, Any, List, Optional
from app.database import db_manager
from app.models.schemas import ToolResult

logger = logging.getLogger(__name__)


class SQLTool:
    """Tool for executing SQL queries."""
    
    # Common SQL patterns for different query types
    SQL_PATTERNS = {
        "top_products": """
            SELECT p.product_name, COUNT(*) as purchase_count
            FROM order_products_prior opp
            JOIN products p ON opp.product_id = p.product_id
            GROUP BY p.product_name
            ORDER BY purchase_count DESC
            LIMIT {limit}
        """,
        
        "top_products_by_department": """
            SELECT p.department, p.product_name, COUNT(*) as purchase_count
            FROM order_products_prior opp
            JOIN products p ON opp.product_id = p.product_id
            WHERE p.department ILIKE '%{department}%'
            GROUP BY p.department, p.product_name
            ORDER BY purchase_count DESC
            LIMIT {limit}
        """,
        
        "temporal_pattern": """
            SELECT 
                o.order_dow as day_of_week,
                o.order_hour_of_day as hour,
                COUNT(*) as order_count
            FROM orders o
            GROUP BY o.order_dow, o.order_hour_of_day
            ORDER BY o.order_dow, o.order_hour_of_day
        """,
        
        "reorder_rate": """
            SELECT 
                p.product_name,
                COUNT(*) as total_purchases,
                SUM(opp.reordered) as reorder_count,
                ROUND(100.0 * SUM(opp.reordered) / COUNT(*), 2) as reorder_rate
            FROM order_products_prior opp
            JOIN products p ON opp.product_id = p.product_id
            GROUP BY p.product_name
            HAVING COUNT(*) > 100
            ORDER BY reorder_rate DESC
            LIMIT {limit}
        """,
        
        "aisle_stats": """
            SELECT 
                a.aisle,
                COUNT(DISTINCT p.product_id) as product_count,
                COUNT(*) as purchase_count
            FROM order_products_prior opp
            JOIN products p ON opp.product_id = p.product_id
            JOIN aisles a ON p.aisle_id = a.aisle_id
            GROUP BY a.aisle
            ORDER BY purchase_count DESC
            LIMIT {limit}
        """
    }
    
    def __init__(self):
        self.db = db_manager
    
    def execute_query(self, query: str, params: Optional[Dict] = None) -> ToolResult:
        """Execute a SQL query and return results."""
        try:
            # Log the query
            logger.info(f"[SQL_TOOL] Executing query: {query[:100]}...")
            if params:
                logger.debug(f"[SQL_TOOL] Query parameters: {params}")
            
            # Execute query
            results = self.db.execute_query(query, params)
            
            # Log successful results
            logger.info(f"[SQL_TOOL] Query succeeded - Retrieved {len(results)} rows")
            if len(results) > 0:
                logger.debug(f"[SQL_TOOL] Sample result: {results[0] if len(results) > 0 else 'None'}")
            
            return ToolResult(
                tool_name="sql_tool",
                success=True,
                data=results,
                metadata={
                    "row_count": len(results),
                    "query": query[:200]
                }
            )
        except Exception as e:
            logger.error(f"[SQL_TOOL] Query failed with error: {e}")
            logger.error(f"[SQL_TOOL] Failed query: {query[:200]}")
            return ToolResult(
                tool_name="sql_tool",
                success=False,
                data=None,
                error=str(e),
                metadata={"query": query[:200]}
            )
    
    def generate_query_for_intent(self, intent: str, query: str, params: Dict = None) -> str:
        """Generate SQL query based on intent and user query."""
        params = params or {}
        params.setdefault("limit", 10)
        
        # Simple keyword-based query generation
        query_lower = query.lower()
        
        if "top" in query_lower and "product" in query_lower:
            if "department" in query_lower:
                # Extract department name
                dept = self._extract_department(query)
                return self.SQL_PATTERNS["top_products_by_department"].format(
                    department=dept,
                    limit=params["limit"]
                )
            else:
                return self.SQL_PATTERNS["top_products"].format(**params)
        
        elif "reorder" in query_lower or "frequent" in query_lower:
            return self.SQL_PATTERNS["reorder_rate"].format(**params)
        
        elif "pattern" in query_lower or "time" in query_lower:
            return self.SQL_PATTERNS["temporal_pattern"]
        
        elif "aisle" in query_lower:
            return self.SQL_PATTERNS["aisle_stats"].format(**params)
        
        else:
            # Return a generic query based on the actual user query
            return self._build_custom_query(query, params)
    
    def _extract_department(self, query: str) -> str:
        """Extract department name from query."""
        # Simple extraction - can be enhanced
        departments = ["produce", "dairy", "snacks", "beverages", "frozen", "meat"]
        for dept in departments:
            if dept in query.lower():
                return dept
        return ""
    
    def _build_custom_query(self, query: str, params: Dict) -> str:
        """Build a custom SQL query based on natural language."""
        # This is a simplified version - in production, you'd use LangChain SQL agent
        query_lower = query.lower()
        
        # Basic pattern matching
        if "count" in query_lower or "how many" in query_lower:
            return f"""
                SELECT COUNT(*) as count
                FROM products
                WHERE LOWER(product_name) LIKE '%{query_lower.split()[-1]}%'
            """
        
        # Default exploratory query
        return f"""
            SELECT p.product_name, p.aisle, p.department
            FROM products p
            WHERE LOWER(p.product_name) LIKE '%{query_lower}%'
            LIMIT {params.get('limit', 10)}
        """
    
    def execute_for_intent(self, intent: str, query: str, params: Optional[Dict] = None) -> ToolResult:
        """Execute query based on intent classification."""
        logger.info(f"[SQL_TOOL] Executing for intent: {intent}")
        logger.info(f"[SQL_TOOL] User query: {query}")
        sql_query = self.generate_query_for_intent(intent, query, params)
        result = self.execute_query(sql_query, params)
        logger.info(f"[SQL_TOOL] Intent execution completed - Success: {result.success}")
        return result


# Global instance
sql_tool = SQLTool()

