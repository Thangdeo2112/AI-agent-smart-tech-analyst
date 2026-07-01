import asyncio
import os
import sys
import uuid
import logging
from dotenv import load_dotenv

# Load environmental variables
load_dotenv()

# Setup root logger
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler("logs/app.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
# Disable verbose ADK logs to keep console clean unless debug is enabled
logging.getLogger("google_adk").setLevel(logging.WARNING)

from config.config import Config
from database.db_manager import DBManager
from agent.core_agent import create_agent
from agent.runner import CustomAgentRunner
from services.formatter_service import export_html_report

# Console colors
BLUE = "\033[94m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
RESET = "\033[0m"
BOLD = "\033[1m"

def print_help():
    print(f"\n{BOLD}Available commands:{RESET}")
    print(f"  {BOLD}research <topic>{RESET} - Starts a research topic and creates reports.")
    print(f"  {BOLD}sessions{RESET}         - Lists all active session histories.")
    print(f"  {BOLD}history <id>{RESET}     - Displays messages from a specific session ID.")
    print(f"  {BOLD}delete <id>{RESET}      - Deletes session and all its database logs.")
    print(f"  {BOLD}export <id> <file>{RESET}- Converts a workspace markdown report to HTML.")
    print(f"  {BOLD}clear{RESET}            - Clears the console terminal.")
    print(f"  {BOLD}help{RESET}             - Prints this help screen.")
    print(f"  {BOLD}exit{RESET}             - Exits the application.")

async def start_interactive_cli():
    # Initialize DB tables
    DBManager.init_db()
    
    # Initialize Core Agent and Runner
    agent = create_agent()
    runner = CustomAgentRunner(agent)

    print(f"\n{BOLD}{CYAN}=================================================={RESET}")
    print(f"{BOLD}{CYAN}     SMART TECH ANALYST - PRODUCTION AGENT        {RESET}")
    print(f"{BOLD}{CYAN}=================================================={RESET}")
    print(f"Database: {YELLOW}{Config.DATABASE_PATH}{RESET}")
    print(f"Workspace: {YELLOW}{Config.WORKSPACE_PATH}{RESET}")
    print_help()

    session_id = f"session_{uuid.uuid4().hex[:8]}"
    DBManager.create_session(session_id, Config.MODEL_NAME)
    print(f"\n{GREEN}Active Session: {BOLD}{session_id}{RESET}")

    while True:
        try:
            line = input(f"\n{BOLD}{BLUE}[user ({session_id})]: {RESET}").strip()
            if not line:
                continue
            
            parts = line.split(" ", 1)
            cmd = parts[0].lower()
            args = parts[1] if len(parts) > 1 else ""

            if cmd == "exit":
                print(f"{CYAN}Goodbye!{RESET}")
                break
            
            elif cmd == "help":
                print_help()
                
            elif cmd == "clear":
                os.system('cls' if os.name == 'nt' else 'clear')
                
            elif cmd == "sessions":
                sessions = DBManager.list_sessions()
                print(f"\n{BOLD}Active Sessions in Database:{RESET}")
                for s in sessions:
                    print(f"  - {BOLD}{s['id']}{RESET} (Created: {s['created_at']}, Model: {s['model']})")
                    
            elif cmd == "history":
                target_id = args.strip()
                if not target_id:
                    print(f"{RED}Error: Please specify a session ID (e.g., 'history session_xyz'){RESET}")
                    continue
                history = DBManager.get_messages(target_id)
                if not history:
                    print(f"{YELLOW}No message logs found for session: {target_id}{RESET}")
                    continue
                print(f"\n{BOLD}Chat Logs for Session {target_id}:{RESET}")
                for msg in history:
                    role_label = f"{BLUE}User" if msg["role"] == "user" else f"{GREEN}Agent"
                    print(f"{BOLD}{role_label}:{RESET} {msg['content']}")
                    
            elif cmd == "delete":
                target_id = args.strip()
                if not target_id:
                    print(f"{RED}Error: Please specify a session ID to delete.{RESET}")
                    continue
                DBManager.delete_session(target_id)
                print(f"{GREEN}Session '{target_id}' and all database logs deleted successfully.{RESET}")
                if target_id == session_id:
                    session_id = f"session_{uuid.uuid4().hex[:8]}"
                    DBManager.create_session(session_id, Config.MODEL_NAME)
                    print(f"{GREEN}Current session reset to: {session_id}{RESET}")
                    
            elif cmd == "export":
                export_parts = args.split(" ", 1)
                if len(export_parts) < 2:
                    print(f"{RED}Error: Use format: export <session_id> <report_filename.md>{RESET}")
                    continue
                
                target_session = export_parts[0].strip()
                filename = export_parts[1].strip()
                
                # Verify report directory
                target_dir = os.path.join(Config.WORKSPACE_PATH, "reports")
                report_path = os.path.join(target_dir, filename)
                
                if not os.path.exists(report_path):
                    print(f"{RED}Error: Report file '{report_path}' not found.{RESET}")
                    continue
                
                with open(report_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                html_path = export_html_report(filename, content)
                DBManager.log_report(target_session, filename.replace(".md", ".html"), html_path, "html")
                print(f"{GREEN}HTML report generated and registered at: {html_path}{RESET}")

            elif cmd == "research":
                topic = args.strip()
                if not topic:
                    print(f"{RED}Error: Please specify a research topic (e.g., 'research Python 3.13 features'){RESET}")
                    continue
                
                print(f"\n{BOLD}{GREEN}[tech_analyst]:{RESET} ", end="", flush=True)
                
                # Execute agent turn, streaming results
                async for chunk in runner.execute_run(session_id, topic):
                    if chunk["type"] == "text":
                        print(chunk["content"], end="", flush=True)
                    elif chunk["type"] == "tool_start":
                        print(f"\n🔧 {YELLOW}Tool: {chunk['name']}({chunk['args']}){RESET}\n{BOLD}{GREEN}[tech_analyst]:{RESET} ", end="", flush=True)
                    elif chunk["type"] == "error":
                        print(f"\n❌ {RED}Error: {chunk['content']}{RESET}")
                print()
                
            else:
                # Default input treated as direct agent query
                print(f"\n{BOLD}{GREEN}[tech_analyst]:{RESET} ", end="", flush=True)
                async for chunk in runner.execute_run(session_id, line):
                    if chunk["type"] == "text":
                        print(chunk["content"], end="", flush=True)
                    elif chunk["type"] == "tool_start":
                        print(f"\n🔧 {YELLOW}Tool: {chunk['name']}({chunk['args']}){RESET}\n{BOLD}{GREEN}[tech_analyst]:{RESET} ", end="", flush=True)
                    elif chunk["type"] == "error":
                        print(f"\n❌ {RED}Error: {chunk['content']}{RESET}")
                print()

        except KeyboardInterrupt:
            print(f"\n{CYAN}Session aborted. Goodbye!{RESET}")
            break
        except Exception as e:
            print(f"\n{RED}Error: {e}{RESET}")

if __name__ == "__main__":
    # Disable Pyreadline warnings on Windows
    import warnings
    warnings.filterwarnings("ignore", category=UserWarning, module="readline")
    
    asyncio.run(start_interactive_cli())
