"""Main agent orchestrator for conversational RAG."""
import logging
from typing import Dict, List, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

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
            logger.info(f"[ORCHESTRATOR] Starting execution of {len(tools)} tools: {', '.join(tools)}")
            
            for tool in tools:
                logger.info(f"[ORCHESTRATOR] Executing tool: {tool}")
                
                if tool == "sql_tool":
                    # Generate and execute SQL query
                    logger.debug(f"[ORCHESTRATOR] SQL tool - Intent: {intent}")
                    result = self.sql_tool.execute_for_intent(intent, query)
                    if result.success:
                        logger.info(f"[ORCHESTRATOR] SQL tool succeeded - Retrieved data")
                        results["sql_data"] = result.data
                    else:
                        logger.error(f"[ORCHESTRATOR] SQL tool failed: {result.error}")
                        results["sql_error"] = result.error
                
                elif tool == "schema_tool":
                    logger.debug(f"[ORCHESTRATOR] Schema tool - Getting schema info")
                    result = self.schema_tool.get_schema_info()
                    if result.success:
                        logger.info(f"[ORCHESTRATOR] Schema tool succeeded")
                        results["schema_info"] = result.data
                    else:
                        logger.error(f"[ORCHESTRATOR] Schema tool failed: {result.error}")
                
                elif tool == "analysis_tool":
                    if "pattern" in query.lower() or "behavior" in query.lower():
                        logger.debug(f"[ORCHESTRATOR] Analysis tool - Running purchasing patterns")
                        result = self.analysis_tool.analyze_purchasing_patterns()
                    else:
                        logger.debug(f"[ORCHESTRATOR] Analysis tool - Running department performance")
                        result = self.analysis_tool.analyze_department_performance()
                    
                    if result.success:
                        logger.info(f"[ORCHESTRATOR] Analysis tool succeeded")
                        results["analysis"] = result.data
                    else:
                        logger.error(f"[ORCHESTRATOR] Analysis tool failed: {result.error}")
                
                elif tool == "recommendation_tool":
                    logger.debug(f"[ORCHESTRATOR] Recommendation tool - Generating insights")
                    # Generate insights from retrieved data
                    if "sql_data" in results:
                        insights = self.recommendation_tool.generate_insights_from_data(
                            results["sql_data"], 
                            "top_products"
                        )
                        logger.info(f"[ORCHESTRATOR] Generated {len(insights)} insights")
                        results["insights"] = [insight.dict() for insight in insights]
                    else:
                        logger.warning(f"[ORCHESTRATOR] No SQL data available for recommendations")
                
                elif tool == "semantic_search_tool":
                    logger.debug(f"[ORCHESTRATOR] Semantic search tool - Processing query")
                    # Semantic search for products
                    # Detect if query is about similarity, categories, or general search
                    query_lower = query.lower()
                    
                    if "similar to" in query_lower or "like" in query_lower:
                        logger.debug(f"[ORCHESTRATOR] Semantic search - Similarity mode")
                        result = self.semantic_search_tool.search_products_like(query, limit=10)
                    elif "in" in query_lower and ("category" in query_lower or "department" in query_lower):
                        logger.debug(f"[ORCHESTRATOR] Semantic search - Category mode")
                        result = self.semantic_search_tool.search_by_category(query, limit=10)
                    else:
                        logger.debug(f"[ORCHESTRATOR] Semantic search - General mode")
                        result = self.semantic_search_tool.search_similar_products(query, limit=10)
                    
                    if result.success:
                        logger.info(f"[ORCHESTRATOR] Semantic search succeeded")
                        results["semantic_results"] = result.data
                    else:
                        logger.error(f"[ORCHESTRATOR] Semantic search failed: {result.error}")
                        results["semantic_error"] = result.error
            
            logger.info(f"[ORCHESTRATOR] Tool execution completed - Retrieved {len(results)} result types: {list(results.keys())}")
            return results
            
        except Exception as e:
            logger.error(f"[ORCHESTRATOR] Tool execution failed: {e}")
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
            logger.info(f"[QUERY_PROCESSOR] Starting query processing for session {session_id}")
            logger.info(f"[QUERY_PROCESSOR] Query: {query}")
            
            # Get conversation history
            logger.debug(f"[QUERY_PROCESSOR] Retrieving conversation history")
            history = self.memory_service.format_history_for_llm(session_id)
            logger.debug(f"[QUERY_PROCESSOR] Retrieved {len(history)} history messages")
            
            # Step 1: Classify intent
            logger.info(f"[QUERY_PROCESSOR] Step 1: Classifying intent...")
            intent = self.classify_intent(query)
            logger.info(f"[QUERY_PROCESSOR] Intent classified as: {intent}")
            
            # Step 2: Select tools
            logger.info(f"[QUERY_PROCESSOR] Step 2: Selecting tools...")
            tools = self.select_tools(query, intent)
            logger.info(f"[QUERY_PROCESSOR] Selected tools: {tools}")
            
            # Step 3: Execute tools
            logger.info(f"[QUERY_PROCESSOR] Step 3: Executing tools...")
            context = self.execute_tools(tools, query, intent)
            logger.info(f"[QUERY_PROCESSOR] Tools executed - Context keys: {list(context.keys())}")
            
            # Step 4: Generate response
            logger.info(f"[QUERY_PROCESSOR] Step 4: Generating response...")
            response = self.generate_response(query, context, history)
            logger.info(f"[QUERY_PROCESSOR] Response generated (length: {len(response)} chars)")
            
            # Step 5: Update memory
            logger.debug(f"[QUERY_PROCESSOR] Updating memory")
            self.memory_service.add_message(session_id, "user", query)
            self.memory_service.add_message(session_id, "assistant", response)
            
            # Step 6: Generate follow-up suggestions
            logger.debug(f"[QUERY_PROCESSOR] Generating follow-up suggestions")
            suggestions = self.recommendation_tool.suggest_follow_up_questions(intent, query)
            logger.info(f"[QUERY_PROCESSOR] Generated {len(suggestions)} suggestions")
            
            logger.info(f"[QUERY_PROCESSOR] Query processing completed successfully")
            return {
                "response": response,
                "intent": intent,
                "tools_used": tools,
                "data": context,
                "suggestions": suggestions
            }
            
        except Exception as e:
            logger.error(f"[QUERY_PROCESSOR] Query processing failed: {e}", exc_info=True)
            return {
                "response": f"I encountered an error: {str(e)}",
                "error": True
            }


# Global agent instance
chat_agent = ChatAgent()

