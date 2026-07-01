import os
from config.config import Config

def validate_path(filename: str) -> str:
    """
    Prevents path traversal by ensuring the filename is restricted 
    to the workspace directory and resolves to a valid absolute path.
    """
    # Normalize the workspace path
    workspace_dir = os.path.abspath(Config.WORKSPACE_PATH)
    
    # Clean up filename from traversal components
    clean_name = os.path.basename(filename)
    
    # Resolve absolute path inside workspace reports directory
    target_path = os.path.abspath(os.path.join(workspace_dir, "reports", clean_name))
    
    # Security check: Ensure it is inside the workspace reports directory
    reports_dir = os.path.join(workspace_dir, "reports")
    if not target_path.startswith(reports_dir):
        raise ValueError(f"Path traversal detected! Path '{target_path}' is outside sandbox workspace.")
        
    return target_path
