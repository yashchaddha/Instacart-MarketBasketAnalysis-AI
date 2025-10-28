"""Main agent orchestrator for conversational RAG."""
import logging
from typing import Dict, List, Any, Optional
from langchain_openai import ChatOpenAI
from langchain.callbacks.base import BaseCallbackHandler
from langchain.schema import HumanMessage, AIMessage, SystemMessage

from app.config import settings
from app.services.memory_service import MemoryService
from app.agents.tools import SQLTool, SchemaTool, AnalysisTool, RecommendationTool
from app.agents.tools.semantic_search_tool import semantic_search_tool
from app.utils.prompts import SYSTEM_PROMPT, INTENT_CLASSIFICATION_PROMPT, TOOL_SELECTION_PROMPT, get_conversation_prompt

logger = logging.getLogger(__name__)


class StreamCallback(BaseCallbackHandler):
    """Callback handler for streaming responses."""
    
    def __init__(self):
        self.tokens = []
    
    def on_llm_new_token(self, token: str, **kwargs) -> None:
        self.tokens.append(token)


class ChatAgent:
    """Main conversational agent orchestrator."""
    
    def __init__(self):
        """Initialize the agent with LLM and tools."""
        self.llm = ChatOpenAI(
            model_name=settings.OPENAI_MODEL,
            temperature=settings.TEMPERATURE,
            openai_api_key=settings.OPENAI_API_KEY
        )
        
        self.memory_service = MemoryService()
        self.sql_tool = SQLTool()
        self.schema_tool = SchemaTool()
        self.analysis_tool = AnalysisTool()
        self.recommendation_tool = RecommendationTool()
        self.semantic_search_tool = semantic_search_tool
        
        logger.info("ChatAgent initialized successfully")
    
    def classify_intent(self, query: str) -> str:
        """Classify user query intent."""
        try:
            prompt = INTENT_CLASSIFICATION_PROMPT.format(query=query)
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            intent = response.content.strip().upper()
            logger.info(f"Intent classified as: {intent}")
            return intent
        except Exception as e:
            logger.error(f"Intent classification failed: {e}")
            return "STATISTICAL"  # Default
    
    def select_tools(self, query: str, intent: str, context: Dict = None) -> List[str]:
        """Select appropriate tools based on query and intent."""
        try:
            context_str = str(context) if context else ""
            prompt = TOOL_SELECTION_PROMPT.format(
                query=query,
                intent=intent,
                context=context_str
            )
            
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            # Parse JSON response
            import json
            content = response.content.strip()
            if content.startswith("```"):
                content = content.strip("```json").strip("```").strip()
            
            decision = json.loads(content)
            tools = decision.get("tools", [])
            
            logger.info(f"Selected tools: {tools}")
            return tools
        except Exception as e:
            logger.error(f"Tool selection failed: {e}, using defaults")
            # Default tool selection based on intent
            return self._default_tool_selection(intent)
    
    def _default_tool_selection(self, intent: str) -> List[str]:
        """Default tool selection based on intent."""
        mapping = {
            "STATISTICAL": ["sql_tool", "analysis_tool"],
            "EXPLORATORY": ["schema_tool", "sql_tool"],
            "PATTERN": ["analysis_tool", "sql_tool"],
            "RECOMMENDATION": ["semantic_search_tool", "sql_tool", "recommendation_tool"],
            "COMPARISON": ["sql_tool", "semantic_search_tool", "analysis_tool"],
            "SEMANTIC_SEARCH": ["semantic_search_tool", "sql_tool"],
            "HYBRID": ["sql_tool", "semantic_search_tool", "analysis_tool"]
        }
        return mapping.get(intent, ["sql_tool"])
    
    def execute_tools(self, tools: List[str], query: str, intent: str) -> Dict[str, Any]:
        """Execute selected tools."""
        results = {}
        
        try:
            for tool in tools:
                if tool == "sql_tool":
                    # Generate and execute SQL query
                    result = self.sql_tool.execute_for_intent(intent, query)
                    if result.success:
                        results["sql_data"] = result.data
                    else:
                        results["sql_error"] = result.error
                
                elif tool == "schema_tool":
                    result = self.schema_tool.get_schema_info()
                    if result.success:
                        results["schema_info"] = result.data
                
                elif tool == "analysis_tool":
                    if "pattern" in query.lower() or "behavior" in query.lower():
                        result = self.analysis_tool.analyze_purchasing_patterns()
                    else:
                        result = self.analysis_tool.analyze_department_performance()
                    
                    if result.success:
                        results["analysis"] = result.data
                
                elif tool == "recommendation_tool":
                    # Generate insights from retrieved data
                    if "sql_data" in results:
                        insights = self.recommendation_tool.generate_insights_from_data(
                            results["sql_data"], 
                            "top_products"
                        )
                        results["insights"] = [insight.dict() for insight in insights]
                
                elif tool == "semantic_search_tool":
                    # Semantic search for products
                    # Detect if query is about similarity, categories, or general search
                    query_lower = query.lower()
                    
                    if "similar to" in query_lower or "like" in query_lower:
                        # Extract product name
                        result = self.semantic_search_tool.search_products_like(query, limit=10)
                    elif "in" in query_lower and ("category" in query_lower or "department" in query_lower):
                        # Category-based search
                        # Extract category from query
                        result = self.semantic_search_tool.search_by_category(query, limit=10)
                    else:
                        # General semantic search
                        result = self.semantic_search_tool.search_similar_products(query, limit=10)
                    
                    if result.success:
                        results["semantic_results"] = result.data
                    else:
                        results["semantic_error"] = result.error
            
            logger.info(f"Tool execution completed, retrieved {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Tool execution failed: {e}")
            return {"error": str(e)}
    
    def generate_response(self, query: str, context: Dict, history: List[Dict]) -> str:
        """Generate conversational response from retrieved data."""
        try:
            # Build context-aware prompt
            conversation_prompt = get_conversation_prompt(query, history)
            
            # Prepare data summary
            data_summary = self._summarize_data(context)
            
            # Final response prompt
            prompt = f"""
{conversation_prompt}

Retrieved Data:
{data_summary}

Instructions:
- Provide a clear, conversational answer to the user's query
- Use the data provided to support your insights
- Be friendly and helpful
- If there are interesting patterns, highlight them
- Keep the response concise but informative
"""
            
            messages = [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            return response.content
            
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return "I apologize, but I encountered an error generating the response."
    
    def _summarize_data(self, context: Dict) -> str:
        """Summarize retrieved data for the LLM."""
        summary_parts = []
        
        for key, value in context.items():
            if key == "sql_data" and isinstance(value, list):
                if value:
                    summary_parts.append(f"\nQuery Results ({len(value)} rows):")
                    summary_parts.append(str(value[:5]))  # First 5 rows
                    if len(value) > 5:
                        summary_parts.append(f"... and {len(value) - 5} more rows")
            
            elif key == "semantic_results" and isinstance(value, list):
                if value:
                    summary_parts.append(f"\nSemantic Search Results ({len(value)} products):")
                    for item in value[:10]:  # First 10 results
                        product_name = item.get("product_name", "Unknown")
                        similarity = item.get("similarity_score", 0)
                        purchase_count = item.get("purchase_count", "N/A")
                        summary_parts.append(
                            f"  - {product_name} (similarity: {similarity:.2f}, "
                            f"purchases: {purchase_count})"
                        )
                    if len(value) > 10:
                        summary_parts.append(f"... and {len(value) - 10} more results")
            
            elif key == "analysis" and isinstance(value, dict):
                summary_parts.append("\nAnalysis Results:")
                for k, v in value.items():
                    summary_parts.append(f"{k}: {str(v)[:200]}")
            
            elif key == "insights":
                summary_parts.append("\nInsights:")
                summary_parts.append(str(value))
        
        return "\n".join(summary_parts) if summary_parts else "No data retrieved"
    
    def process_query(self, query: str, session_id: str) -> Dict[str, Any]:
        """Process a user query end-to-end."""
        try:
            logger.info(f"Processing query for session {session_id}: {query}")
            
            # Get conversation history
            history = self.memory_service.format_history_for_llm(session_id)
            
            # Step 1: Classify intent
            intent = self.classify_intent(query)
            
            # Step 2: Select tools
            tools = self.select_tools(query, intent)
            
            # Step 3: Execute tools
            context = self.execute_tools(tools, query, intent)
            
            # Step 4: Generate response
            response = self.generate_response(query, context, history)
            
            # Step 5: Update memory
            self.memory_service.add_message(session_id, "user", query)
            self.memory_service.add_message(session_id, "assistant", response)
            
            # Step 6: Generate follow-up suggestions
            suggestions = self.recommendation_tool.suggest_follow_up_questions(intent, query)
            
            return {
                "response": response,
                "intent": intent,
                "tools_used": tools,
                "data": context,
                "suggestions": suggestions
            }
            
        except Exception as e:
            logger.error(f"Query processing failed: {e}")
            return {
                "response": f"I encountered an error: {str(e)}",
                "error": True
            }


# Global agent instance
chat_agent = ChatAgent()

