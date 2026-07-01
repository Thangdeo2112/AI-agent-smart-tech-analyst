import os
# pyrefly: ignore [missing-import]
from google.adk import Agent
from config.config import Config
from tools.web_search import search_web
from tools.report_writer import write_report_file
from tools.file_helper import list_workspace_reports, read_workspace_report
from tools.date_calculator import get_system_time, calculate_expression
from mcp_integration.mcp_client import filesystem_mcp_toolset

# Resolve absolute prompts path
PROMPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prompts")

def load_prompt_file(filename: str) -> str:
    """Helper to load decoupled prompt instructions."""
    path = os.path.join(PROMPTS_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def create_agent() -> Agent:
    """
    Instantiates the Google ADK Agent bound with tools, system instructions,
    and the filesystem Model Context Protocol (MCP) server connection.
    """
    # Load separate prompt contents
    system_instruction = load_prompt_file("system_prompt.txt")
    research_instruction = load_prompt_file("research_prompt.txt")
    report_instruction = load_prompt_file("report_prompt.txt")
    
    # Combined instruction payload
    combined_instructions = (
        f"{system_instruction}\n\n"
        f"### Research Rules:\n{research_instruction}\n\n"
        f"### Report Styling Rules:\n{report_instruction}"
    )

    agent = Agent(
        model=Config.MODEL_NAME,
        name='tech_analyst',
        description="A modular, production-ready Research and Technology Analyst Agent.",
        instruction=combined_instructions,
        tools=[
            search_web,
            write_report_file,
            list_workspace_reports,
            read_workspace_report,
            get_system_time,
            calculate_expression,
            filesystem_mcp_toolset
        ]
    )
    return agent
