import time
import uuid
import logging
from datetime import datetime
# pyrefly: ignore [missing-import]
from google.adk.runners import InMemoryRunner
from google.genai import types
from database.db_manager import DBManager
from config.config import Config

logger = logging.getLogger("smart_analyst.agent.runner")

class CustomAgentRunner:
    def __init__(self, agent):
        self.runner = InMemoryRunner(agent=agent)
        self.agent = agent

    #Ở ADK có 3 thứ cần thiết cho mỗi Agent:
    #MODEL: LLM muốn dùng (gemini, openai…)
    #INSTRUCTION: prompt + tools
    #SESSION ID: định danh phiên hội thoại
    #Class này là nơi “cấp phát” 3 thứ trên để chạy Agent theo yêu cầu
    #Ngoài ra nó quản lý luôn 3 luồng event: TEXT (nói), TOOL_START (bắt đầu dùng tool), TOOL_RESPONSE (kết quả tool)
    async def execute_run(self, session_id: str, query: str):
        """
        Executes a reasoning turn for the query inside a specific session ID,
        streaming events, logging tool executions, errors, latency, and tokens to SQLite.
        """
        run_id = f"run_{uuid.uuid4().hex[:12]}"
        started_at = datetime.now().isoformat() # thời gian bắt đầu run (isoformat)
        start_time = time.time() # thời gian bắt đầu run (float)
        
        # Initialize token counters
        prompt_tokens = 0
        completion_tokens = 0
        
        logger.info(f"Starting agent run '{run_id}' for session '{session_id}'")
        
        # Initialize the run record in SQLite first
        DBManager.start_run(run_id, session_id, started_at)
        
        # Log user query in SQLite
        DBManager.log_message(session_id, "user", query)
        
        user_message = types.Content(role='user', parts=[types.Part(text=query)])
        assistant_reply_parts = []
        
        try:
            # Check and initialize session in Google ADK's SessionService
            existing_session = await self.runner.session_service.get_session(
                app_name=self.runner.app_name,
                user_id="default_user",
                session_id=session_id
            )
            if not existing_session:
                await self.runner.session_service.create_session(
                    app_name=self.runner.app_name,
                    user_id="default_user",
                    session_id=session_id
                )

            # Execute run loop async generator
            async for event in self.runner.run_async(
                new_message=user_message,
                session_id=session_id,
                user_id="default_user"
            ):
                # Process content parts (text chunks & tool calls)
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            # Stream text output to CLI
                            yield {"type": "text", "content": part.text}
                            assistant_reply_parts.append(part.text)
                            
                        elif part.function_call:
                            tool_name = part.function_call.name
                            args = str(part.function_call.args)
                            yield {"type": "tool_start", "name": tool_name, "args": args}
                            
                            # Log tool invocation to terminal/file logs
                            logger.info(f"Tool Invoked: {tool_name}({args})")
                            
                            # Track tool call start time
                            tool_start = time.time()
                            
                            # Note: Actual execution and response retrieval is handled internally by ADK.
                            # We record the call details when the function response returns.
                            
                        elif part.function_response:
                            tool_name = part.function_response.name
                            response = str(part.function_response.response)
                            tool_latency = (time.time() - tool_start) * 1000 if 'tool_start' in locals() else 0
                            
                            # Log tool call response details in SQLite
                            DBManager.log_tool_call(
                                run_id=run_id,
                                tool_name=tool_name,
                                args=locals().get("args", "{}"),
                                response=response,
                                latency=tool_latency
                            )
                            logger.info(f"Tool {tool_name} returned response (latency: {tool_latency:.1f}ms)")
                            
            # Construct final reply
            full_reply = "".join(assistant_reply_parts)
            if full_reply:
                # Log assistant response to SQLite
                DBManager.log_message(session_id, "assistant", full_reply)
                
            # Log run metrics
            latency_ms = (time.time() - start_time) * 1000
            
            # ADK models usually load token information, if unavailable we log estimation
            prompt_tokens = len(query) // 4 + 1000  # Conservative estimate including instruction
            completion_tokens = len(full_reply) // 4
            
            DBManager.update_run(
                run_id=run_id,
                latency=latency_ms,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens
            )
            logger.info(f"Agent run completed. Latency: {latency_ms:.1f}ms. Prompt tokens: {prompt_tokens}, Completion: {completion_tokens}")
            
        except Exception as e:
            # Log failure in SQLite errors table
            error_msg = str(e)
            logger.error(f"Error during agent execution: {error_msg}")
            DBManager.log_error(run_id=run_id, step="agent_execution_loop", error_message=error_msg)
            yield {"type": "error", "content": error_msg}
