import logging
from utils.security import validate_path

logger = logging.getLogger("smart_analyst.tools.report_writer")

def write_report_file(filename: str, content: str) -> str:
    """
    Saves the researched report content as a markdown file inside the workspace.
    Returns the absolute path of the saved file.
    """
    logger.info(f"Writing report file: '{filename}'")
    try:
        # Validate target path for path traversal protection
        safe_path = validate_path(filename)
        
        # Write report content
        with open(safe_path, "w", encoding="utf-8") as f:
            f.write(content)
            
        success_msg = f"Report saved successfully at: {safe_path}"
        logger.info(success_msg)
        return success_msg
    except Exception as e:
        error_msg = f"Error writing report file: {str(e)}"
        logger.error(error_msg)
        return error_msg
