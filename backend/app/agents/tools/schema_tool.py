"""Schema exploration tool."""
import logging
from typing import Dict, Any
from app.database import db_manager
from app.models.schemas import ToolResult

logger = logging.getLogger(__name__)


class SchemaTool:
    """Tool for exploring database schema and metadata."""
    
    SCHEMA_INFO = {
        "tables": [
            {
                "name": "aisles",
                "description": "Product aisle information",
                "columns": ["aisle_id", "aisle"],
                "row_count": "~134"
            },
            {
                "name": "departments",
                "description": "Product department categories",
                "columns": ["department_id", "department"],
                "row_count": "~21"
            },
            {
                "name": "products",
                "description": "Product details with aisle and department relationships",
                "columns": ["product_id", "product_name", "aisle_id", "department_id", "aisle", "department"],
                "row_count": "~49,688"
            },
            {
                "name": "orders",
                "description": "Order information with temporal data",
                "columns": ["order_id", "user_id", "eval_set", "order_number", "order_dow", "order_hour_of_day", "days_since_prior_order"],
                "row_count": "~3.2M"
            },
            {
                "name": "order_products_prior",
                "description": "Order-product relationships with enriched data",
                "columns": ["order_id", "product_id", "add_to_cart_order", "reordered", "product_name", "aisle_id", "department_id", "aisle", "department", "user_id", "eval_set", "order_number", "order_dow", "order_hour_of_day", "days_since_prior_order"],
                "row_count": "~32M+"
            }
        ],
        "relationships": [
            "products.aisle_id → aisles.aisle_id",
            "products.department_id → departments.department_id",
            "order_products_prior.order_id → orders.order_id",
            "order_products_prior.product_id → products.product_id"
        ],
        "key_metrics": {
            "total_products": 49688,
            "total_aisles": 134,
            "total_departments": 21,
            "total_orders": "~3.2M",
            "total_order_items": "~32M+"
        }
    }
    
    def __init__(self):
        self.db = db_manager
    
    def get_schema_info(self) -> ToolResult:
        """Get database schema information."""
        try:
            logger.info("Retrieving schema information")
            
            return ToolResult(
                tool_name="schema_tool",
                success=True,
                data=self.SCHEMA_INFO,
                metadata={"info_type": "schema"}
            )
        except Exception as e:
            logger.error(f"Failed to get schema info: {e}")
            return ToolResult(
                tool_name="schema_tool",
                success=False,
                data=None,
                error=str(e)
            )
    
    def get_table_info(self, table_name: str) -> ToolResult:
        """Get information about a specific table."""
        try:
            # Get row count
            count_query = f"SELECT COUNT(*) as count FROM {table_name}"
            result = self.db.execute_query(count_query)
            row_count = result[0].get("count", 0) if result else 0
            
            # Get column info
            column_query = f"""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = '{table_name}'
                ORDER BY ordinal_position
            """
            columns_result = self.db.execute_query(column_query)
            
            # Get sample data
            sample_query = f"SELECT * FROM {table_name} LIMIT 5"
            sample_result = self.db.execute_query(sample_query)
            
            return ToolResult(
                tool_name="schema_tool",
                success=True,
                data={
                    "table_name": table_name,
                    "row_count": row_count,
                    "columns": columns_result,
                    "sample": sample_result
                },
                metadata={"info_type": "table_detail"}
            )
        except Exception as e:
            logger.error(f"Failed to get table info: {e}")
            return ToolResult(
                tool_name="schema_tool",
                success=False,
                data=None,
                error=str(e)
            )
    
    def search_products(self, search_term: str, limit: int = 10) -> ToolResult:
        """Search for products matching a term."""
        try:
            query = f"""
                SELECT product_id, product_name, aisle, department
                FROM products
                WHERE LOWER(product_name) LIKE '%{search_term.lower()}%'
                LIMIT {limit}
            """
            results = self.db.execute_query(query)
            
            return ToolResult(
                tool_name="schema_tool",
                success=True,
                data=results,
                metadata={"search_term": search_term, "result_count": len(results)}
            )
        except Exception as e:
            logger.error(f"Failed to search products: {e}")
            return ToolResult(
                tool_name="schema_tool",
                success=False,
                data=None,
                error=str(e)
            )
    
    def get_departments(self) -> ToolResult:
        """Get list of all departments."""
        try:
            query = "SELECT department_id, department FROM departments ORDER BY department"
            results = self.db.execute_query(query)
            
            return ToolResult(
                tool_name="schema_tool",
                success=True,
                data={"departments": results},
                metadata={"count": len(results)}
            )
        except Exception as e:
            logger.error(f"Failed to get departments: {e}")
            return ToolResult(
                tool_name="schema_tool",
                success=False,
                data=None,
                error=str(e)
            )
    
    def get_aisles(self) -> ToolResult:
        """Get list of all aisles."""
        try:
            query = "SELECT aisle_id, aisle FROM aisles ORDER BY aisle"
            results = self.db.execute_query(query)
            
            return ToolResult(
                tool_name="schema_tool",
                success=True,
                data={"aisles": results},
                metadata={"count": len(results)}
            )
        except Exception as e:
            logger.error(f"Failed to get aisles: {e}")
            return ToolResult(
                tool_name="schema_tool",
                success=False,
                data=None,
                error=str(e)
            )


# Global instance
schema_tool = SchemaTool()

