"""Recommendation and insight generation tool."""
import logging
from typing import Dict, Any, List
from app.database import db_manager
from app.models.schemas import ToolResult, InsightData

logger = logging.getLogger(__name__)


class RecommendationTool:
    """Tool for generating insights and recommendations."""
    
    def __init__(self):
        self.db = db_manager
    
    def generate_insights_from_data(self, data: Any, data_type: str) -> List[InsightData]:
        """Generate insights from retrieved data."""
        insights = []
        
        try:
            if data_type == "top_products":
                if isinstance(data, list) and len(data) > 0:
                    top_product = data[0]
                    insights.append(InsightData(
                        title="Most Popular Product",
                        value=top_product.get("product_name", "Unknown"),
                        description=f"Purchased {top_product.get('purchase_count', 0):,} times"
                    ))
            
            elif data_type == "temporal_pattern":
                if isinstance(data, list):
                    # Find peak ordering day
                    max_day = max(data, key=lambda x: x.get("order_count", 0))
                    insights.append(InsightData(
                        title="Peak Ordering Day",
                        value=max_day.get("day_name", "Unknown"),
                        description=f"{max_day.get('order_count', 0):,} orders on this day"
                    ))
            
            elif data_type == "reorder_analysis":
                if isinstance(data, list):
                    for item in data:
                        insights.append(InsightData(
                            title=item.get("purchase_type", ""),
                            value=f"{item.get('percentage', 0)}%",
                            description=f"Total count: {item.get('count', 0):,}"
                        ))
            
            elif data_type == "department_performance":
                if isinstance(data, list) and len(data) > 0:
                    top_dept = data[0]
                    insights.append(InsightData(
                        title="Highest Performing Department",
                        value=top_dept.get("department", ""),
                        description=f"Average items per order: {top_dept.get('avg_items_per_order', 0)}"
                    ))
            
        except Exception as e:
            logger.error(f"Failed to generate insights: {e}")
        
        return insights
    
    def suggest_follow_up_questions(self, query_type: str, query: str) -> List[str]:
        """Suggest relevant follow-up questions."""
        suggestions = []
        
        query_lower = query.lower()
        
        # Product-focused queries
        if "product" in query_lower or "item" in query_lower:
            suggestions.extend([
                "Which aisle has the most variety of products?",
                "What products are frequently bought together?",
                "What is the reorder rate for these products?"
            ])
        
        # Time-focused queries
        if "time" in query_lower or "when" in query_lower or "day" in query_lower:
            suggestions.extend([
                "What time of day do customers order the most?",
                "Which day of the week has the highest order volume?",
                "Are there seasonal patterns in ordering?"
            ])
        
        # Department-focused queries
        if "department" in query_lower or "aisle" in query_lower:
            suggestions.extend([
                "What are the top products in this department?",
                "How does this department compare to others?",
                "What is the average basket size for this department?"
            ])
        
        # Pattern-focused queries
        if "pattern" in query_lower or "trend" in query_lower:
            suggestions.extend([
                "What products are commonly reordered?",
                "What are the purchasing patterns by day of week?",
                "Which products have the highest repeat purchase rate?"
            ])
        
        # Default suggestions
        if not suggestions:
            suggestions.extend([
                "Tell me about the most popular products",
                "What are the purchasing patterns?",
                "Show me department statistics"
            ])
        
        return suggestions[:3]  # Return top 3
    
    def format_for_visualization(self, data: Any, data_type: str) -> Dict[str, Any]:
        """Format data for frontend visualization."""
        try:
            if isinstance(data, list):
                if data_type in ["top_products", "aisle_stats"]:
                    return {
                        "type": "bar_chart",
                        "data": [
                            {"name": item.get("product_name", item.get("aisle", "Unknown")), 
                             "value": item.get("purchase_count", 0)} 
                            for item in data
                        ]
                    }
                
                elif data_type == "temporal_pattern":
                    return {
                        "type": "line_chart",
                        "data": [
                            {"x": item.get("day_name", item.get("hour", "")), 
                             "y": item.get("order_count", 0)} 
                            for item in data
                        ]
                    }
            
            return {"type": "table", "data": data}
        except Exception as e:
            logger.error(f"Failed to format data: {e}")
            return {"type": "text", "data": str(data)}
    
    def get_product_recommendations(self, product_name: str) -> ToolResult:
        """Get product recommendations based on similar products."""
        try:
            # Find products frequently bought with this product
            query = """
                WITH target_product AS (
                    SELECT DISTINCT order_id
                    FROM order_products_prior
                    WHERE LOWER(product_name) LIKE '%{product}%'
                )
                SELECT 
                    opp.product_name,
                    COUNT(*) as co_purchase_count
                FROM order_products_prior opp
                JOIN target_product tp ON opp.order_id = tp.order_id
                WHERE opp.product_name NOT LIKE '%{product}%'
                GROUP BY opp.product_name
                ORDER BY co_purchase_count DESC
                LIMIT 5
            """.format(product=product_name.lower())
            
            results = self.db.execute_query(query)
            
            return ToolResult(
                tool_name="recommendation_tool",
                success=True,
                data={"recommendations": results},
                metadata={"base_product": product_name}
            )
        except Exception as e:
            logger.error(f"Failed to get recommendations: {e}")
            return ToolResult(
                tool_name="recommendation_tool",
                success=False,
                data=None,
                error=str(e)
            )


# Global instance
recommendation_tool = RecommendationTool()

