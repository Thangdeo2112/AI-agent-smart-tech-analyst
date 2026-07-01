import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

class Config:
    # Model Configurations
    MODEL_NAME = os.getenv("MODEL_NAME", "gemini-3.1-flash-lite")
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))
    MAX_TOKENS = int(os.getenv("MAX_TOKENS", "4096"))
    
    # Provider Settings
    SEARCH_PROVIDER = os.getenv("SEARCH_PROVIDER", "duckduckgo")
    
    # Paths (Base paths resolved from project root)
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATABASE_PATH = os.path.join(BASE_DIR, os.getenv("DATABASE_PATH", "database/chat_history.db"))
    WORKSPACE_PATH = os.path.join(BASE_DIR, os.getenv("WORKSPACE_PATH", "workspace"))
    LOG_FILE_PATH = os.path.join(BASE_DIR, "logs/app.log")
    
    # Logging & Debugging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # MCP (Model Context Protocol) Server settings
    MCP_SERVER = os.getenv("MCP_SERVER", "@modelcontextprotocol/server-filesystem")
    
    # Network / API settings
    TIMEOUT = int(os.getenv("TIMEOUT", "30"))

# Create workspace and database folders if they do not exist
os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
os.makedirs(os.path.join(Config.WORKSPACE_PATH, "reports"), exist_ok=True)
os.makedirs(os.path.dirname(Config.LOG_FILE_PATH), exist_ok=True)
