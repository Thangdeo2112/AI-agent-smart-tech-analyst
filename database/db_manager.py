import sqlite3
from datetime import datetime
from config.config import Config
from database.models import (
    CREATE_SESSIONS_TABLE,
    CREATE_MESSAGES_TABLE,
    CREATE_RUNS_TABLE,
    CREATE_TOOL_CALLS_TABLE,
    CREATE_REPORTS_TABLE,
    CREATE_ERRORS_TABLE
)


class DBManager:
    @staticmethod
    def get_connection():
        """Returns a new SQLite connection with thread safety."""
        conn = sqlite3.connect(Config.DATABASE_PATH)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    #Toàn bộ dùng @classmethod + with cls.get_connection() as conn:
    #with đảm bảo connection tự đóng, tự rollback nếu có exception
    #Mỗi lệnh đều tự conn.commit() — nghĩa là mỗi thao tác là 1 transaction riêng biệt, không gộp nhiều bước lại
    @classmethod
    def init_db(cls):
        """Initializes tables using SQLite schemas."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(CREATE_SESSIONS_TABLE)
            cursor.execute(CREATE_MESSAGES_TABLE)
            cursor.execute(CREATE_RUNS_TABLE)
            cursor.execute(CREATE_TOOL_CALLS_TABLE)
            cursor.execute(CREATE_REPORTS_TABLE)
            cursor.execute(CREATE_ERRORS_TABLE)
            conn.commit()

    @classmethod
    def create_session(cls, session_id: str, model_name: str):
        """Creates a session context."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR IGNORE INTO sessions (id, created_at, meta_model_name) VALUES (?, ?, ?)",
                (session_id, datetime.now().isoformat(), model_name)
            )
            conn.commit()

    @classmethod
    def log_message(cls, session_id: str, role: str, content: str):
        """Logs chat messages."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
                (session_id, role, content, datetime.now().isoformat())
            )
            conn.commit()

    @classmethod
    def get_messages(cls, session_id: str):
        """Fetches history context."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT role, content FROM messages WHERE session_id = ? ORDER BY id ASC",
                (session_id,)
            )
            return [{"role": r[0], "content": r[1]} for r in cursor.fetchall()]

    @classmethod
    def start_run(cls, run_id: str, session_id: str, started_at: str):
        """Initializes a run record to prevent foreign key errors for tool calls."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO agent_runs (run_id, session_id, started_at, latency_ms, prompt_tokens, completion_tokens) VALUES (?, ?, ?, NULL, NULL, NULL)",
                (run_id, session_id, started_at)
            )
            conn.commit()

    @classmethod
    def update_run(cls, run_id: str, latency: float, prompt_tokens: int, completion_tokens: int):
        """Updates run execution metrics upon completion."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE agent_runs SET latency_ms = ?, prompt_tokens = ?, completion_tokens = ? WHERE run_id = ?",
                (latency, prompt_tokens, completion_tokens, run_id)
            )
            conn.commit()

    @classmethod
    def log_tool_call(cls, run_id: str, tool_name: str, args: str, response: str, latency: float):
        """Logs tool calls."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tool_calls (run_id, tool_name, arguments, response, latency_ms) VALUES (?, ?, ?, ?, ?)",
                (run_id, tool_name, args, response, latency)
            )
            conn.commit()

    @classmethod
    def log_report(cls, session_id: str, file_name: str, file_path: str, format_type: str):
        """Logs generated reports metadata."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO reports (session_id, file_name, file_path, format, created_at) VALUES (?, ?, ?, ?, ?)",
                (session_id, file_name, file_path, format_type, datetime.now().isoformat())
            )
            conn.commit()

    @classmethod
    def log_error(cls, run_id: str | None, step: str, error_message: str):
        """Logs step failures."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO errors (run_id, step, error_message, timestamp) VALUES (?, ?, ?, ?)",
                (run_id, step, error_message, datetime.now().isoformat())
            )
            conn.commit()

    @classmethod
    def list_sessions(cls):
        """Lists all registered sessions."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, created_at, meta_model_name FROM sessions ORDER BY created_at DESC")
            return [{"id": r[0], "created_at": r[1], "model": r[2]} for r in cursor.fetchall()]

    @classmethod
    def delete_session(cls, session_id: str):
        """Deletes session (Cascade removes dependent messages, runs, tool_calls, reports)."""
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
            conn.commit()
