import os
import logging
from utils.security import validate_path
from config.config import Config

logger = logging.getLogger("smart_analyst.tools.file_helper")

def list_workspace_reports() -> str:
    """
    Lists all reports saved in the workspace.
    """
    logger.info("Listing workspace reports.")
    try:
        reports_dir = os.path.join(os.path.abspath(Config.WORKSPACE_PATH), "reports")
        if not os.path.exists(reports_dir):
            return "No reports directory found."
        
        files = os.listdir(reports_dir)
        if not files:
            return "No reports found in the workspace."
            
        return "\n".join([f"- {f}" for f in files])
    except Exception as e:
        return f"Error listing reports: {str(e)}"

def read_workspace_report(filename: str) -> str:
    """
    Reads the contents of a report from the workspace reports directory.
    """
    logger.info(f"Reading workspace report: '{filename}'")
    try:
        safe_path = validate_path(filename)
        if not os.path.exists(safe_path):
            return f"Report '{filename}' not found."
            
        with open(safe_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading report: {str(e)}"
