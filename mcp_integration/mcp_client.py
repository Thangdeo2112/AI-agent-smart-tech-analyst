import os
import logging
from config.config import Config
# pyrefly: ignore [missing-import]
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from mcp import StdioServerParameters

logger = logging.getLogger("smart_analyst.mcp")

# Resolve absolute path for report exports
reports_workspace = os.path.join(os.path.abspath(Config.WORKSPACE_PATH), "reports")
os.makedirs(reports_workspace, exist_ok=True)

logger.info(f"Initializing Filesystem MCP Server connection parameters for: '{reports_workspace}'")

# Configure connection parameter to run the modelcontextprotocol/server-filesystem server using npx
filesystem_mcp_toolset = McpToolset(
    connection_params=StdioServerParameters(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-filesystem", reports_workspace]
    )
)
