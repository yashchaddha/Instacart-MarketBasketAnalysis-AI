"""Data analysis and pattern detection tool."""
import logging
from typing import Dict, Any, List
from app.database import db_manager
from app.models.schemas import ToolResult

logger = logging.getLogger(__name__)


class AnalysisTool:
    """Tool for performing data analysis and pattern detection."""
    
    def __init__(self):
        self.db = db_manager
    
    def analyze_purchasing_patterns(self, limit: int = 10) -> ToolResult:
        """Analyze general purchasing patterns."""
        try:
            logger.info(f"[ANALYSIS_TOOL] Starting purchasing pattern analysis (limit={limit})")
            queries = {
                "day_of_week": """
                    SELECT 
                        order_dow,
                        CASE order_dow
                            WHEN 0 THEN 'Sunday'
                            WHEN 1 THEN 'Monday'
                            WHEN 2 THEN 'Tuesday'
                            WHEN 3 THEN 'Wednesday'
                            WHEN 4 THEN 'Thursday'
                            WHEN 5 THEN 'Friday'
                            WHEN 6 THEN 'Saturday'
                        END as day_name,
                        COUNT(*) as order_count
                    FROM orders
                    GROUP BY order_dow
                    ORDER BY order_count DESC
                """,
                
                "hour_of_day": """
                    SELECT 
                        order_hour_of_day,
                        COUNT(*) as order_count
                    FROM orders
                    GROUP BY order_hour_of_day
                    ORDER BY order_hour_of_day
                """,
                
                "reorder_analysis": """
                    SELECT 
                        CASE 
                            WHEN reordered = 1 THEN 'Reordered'
                            ELSE 'First Time Purchase'
                        END as purchase_type,
                        COUNT(*) as count,
                        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER(), 2) as percentage
                    FROM order_products_prior
                    GROUP BY reordered
                """
            }
            
            results = {}
            for analysis_type, query in queries.items():
                logger.debug(f"[ANALYSIS_TOOL] Analyzing: {analysis_type}")
                query_results = self.db.execute_query(query)
                results[analysis_type] = query_results
                logger.debug(f"[ANALYSIS_TOOL] {analysis_type} - Retrieved {len(query_results)} rows")
            
            logger.info(f"[ANALYSIS_TOOL] Pattern analysis completed successfully")
            logger.info(f"[ANALYSIS_TOOL] Analyzed {len(results)} pattern types")
            return ToolResult(
                tool_name="analysis_tool",
                success=True,
                data=results,
                metadata={"analysis_types": list(results.keys())}
            )
        except Exception as e:
            logger.error(f"[ANALYSIS_TOOL] Pattern analysis failed: {e}")
            return ToolResult(
                tool_name="analysis_tool",
                success=False,
                data=None,
                error=str(e)
            )
    
    def basket_analysis(self, product_limit: int = 5) -> ToolResult:
        """Perform market basket analysis."""
        try:
            logger.info(f"[ANALYSIS_TOOL] Starting market basket analysis (limit={product_limit})")
            # Get products frequently bought together
            basket_query = """
                WITH product_pairs AS (
                    SELECT 
                        a.product_id as product_a_id,
                        pa.product_name as product_a_name,
                        b.product_id as product_b_id,
                        pb.product_name as product_b_name,
                        COUNT(*) as co_occurrence
                    FROM order_products_prior a
                    JOIN order_products_prior b 
                        ON a.order_id = b.order_id 
                        AND a.product_id < b.product_id
                    JOIN products pa ON a.product_id = pa.product_id
                    JOIN products pb ON b.product_id = pb.product_id
                    GROUP BY a.product_id, pa.product_name, b.product_id, pb.product_name
                    HAVING COUNT(*) > 100
                )
                SELECT 
                    product_a_name,
                    product_b_name,
                    co_occurrence
                FROM product_pairs
                ORDER BY co_occurrence DESC
                LIMIT {limit}
            """.format(limit=product_limit)
            
            results = self.db.execute_query(basket_query)
            logger.info(f"[ANALYSIS_TOOL] Basket analysis completed - Retrieved {len(results)} product pairs")
            if len(results) > 0:
                logger.debug(f"[ANALYSIS_TOOL] Top pair: {results[0] if len(results) > 0 else 'None'}")
            
            return ToolResult(
                tool_name="analysis_tool",
                success=True,
                data={"basket_analysis": results},
                metadata={"analysis_type": "market_basket"}
            )
        except Exception as e:
            logger.error(f"[ANALYSIS_TOOL] Basket analysis failed: {e}")
            return ToolResult(
                tool_name="analysis_tool",
                success=False,
                data=None,
                error=str(e)
            )
    
    def analyze_department_performance(self) -> ToolResult:
        """Analyze performance metrics by department."""
        try:
            logger.info("[ANALYSIS_TOOL] Starting department performance analysis")
            query = """
                SELECT 
                    p.department,
                    COUNT(DISTINCT op.product_id) as unique_products,
                    COUNT(*) as total_purchases,
                    COUNT(DISTINCT op.order_id) as unique_orders,
                    ROUND(COUNT(*)::numeric / COUNT(DISTINCT op.order_id), 2) as avg_items_per_order,
                    ROUND(100.0 * SUM(op.reordered) / COUNT(*), 2) as reorder_rate
                FROM order_products_prior op
                JOIN products p ON op.product_id = p.product_id
                GROUP BY p.department
                ORDER BY total_purchases DESC
            """
            
            results = self.db.execute_query(query)
            logger.info(f"[ANALYSIS_TOOL] Department analysis completed - Retrieved {len(results)} departments")
            if len(results) > 0:
                logger.debug(f"[ANALYSIS_TOOL] Top department: {results[0] if len(results) > 0 else 'None'}")
            
            return ToolResult(
                tool_name="analysis_tool",
                success=True,
                data={"department_performance": results},
                metadata={"analysis_type": "department"}
            )
        except Exception as e:
            logger.error(f"[ANALYSIS_TOOL] Department analysis failed: {e}")
            return ToolResult(
                tool_name="analysis_tool",
                success=False,
                data=None,
                error=str(e)
            )
    
    def analyze_user_behavior(self, sample_size: int = 1000) -> ToolResult:
        """Analyze user purchasing behavior."""
        try:
            logger.info(f"[ANALYSIS_TOOL] Starting user behavior analysis (sample_size={sample_size})")
            queries = {
                "order_size_distribution": """
                    SELECT 
                        item_count,
                        COUNT(*) as user_count
                    FROM (
                        SELECT 
                            user_id,
                            MAX(order_number) as max_order,
                            COUNT(DISTINCT product_id) as item_count
                        FROM order_products_prior
                        GROUP BY user_id
                        LIMIT {sample_size}
                    ) user_stats
                    GROUP BY item_count
                    ORDER BY item_count
                """.format(sample_size=sample_size),
                
                "reorder_frequency": """
                    SELECT 
                        CASE 
                            WHEN AVG(reordered) > 0.5 THEN 'High Reorder Rate'
                            WHEN AVG(reordered) > 0.3 THEN 'Medium Reorder Rate'
                            ELSE 'Low Reorder Rate'
                        END as reorder_category,
                        COUNT(*) as product_count
                    FROM (
                        SELECT 
                            product_id,
                            AVG(reordered::numeric) as avg_reordered
                        FROM order_products_prior
                        GROUP BY product_id
                        LIMIT {sample_size}
                    ) product_stats
                    GROUP BY 
                        CASE 
                            WHEN avg_reordered > 0.5 THEN 'High Reorder Rate'
                            WHEN avg_reordered > 0.3 THEN 'Medium Reorder Rate'
                            ELSE 'Low Reorder Rate'
                        END
                """.format(sample_size=sample_size)
            }
            
            results = {}
            for analysis_type, query in queries.items():
                logger.debug(f"[ANALYSIS_TOOL] Analyzing user behavior: {analysis_type}")
                query_results = self.db.execute_query(query)
                results[analysis_type] = query_results
                logger.debug(f"[ANALYSIS_TOOL] {analysis_type} - Retrieved {len(query_results)} results")
            
            logger.info(f"[ANALYSIS_TOOL] User behavior analysis completed successfully")
            return ToolResult(
                tool_name="analysis_tool",
                success=True,
                data=results,
                metadata={"analysis_type": "user_behavior"}
            )
        except Exception as e:
            logger.error(f"[ANALYSIS_TOOL] User behavior analysis failed: {e}")
            return ToolResult(
                tool_name="analysis_tool",
                success=False,
                data=None,
                error=str(e)
            )


# Global instance
analysis_tool = AnalysisTool()

