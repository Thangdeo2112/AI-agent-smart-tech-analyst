# Smart Tech Analyst: Production-Style AI Agent

An educational, fully-featured AI Research Agent built using **Google Agent Development Kit (Google ADK)**. This project demonstrates modular software engineering patterns applied to AI agent architectures, separating concerns into distinct, testable modules.

---

## 1. Directory Structure

```
smart_tech_analyst/
├── config/             # Pydantic/environment loader settings
├── database/           # Relational SQLite session & execution logging
├── agent/              # Google ADK agent definition & custom runner stream
├── prompts/            # Decoupled text prompts (version-control friendly)
├── tools/              # Mathematical, Workspace, Date & Web Search tools
├── mcp/                # Filesystem Model Context Protocol client
├── services/           # Formatter service (Markdown to styled HTML)
├── utils/              # Path validation (Path traversal sandboxing)
├── workspace/          # Safe folder for generated files
└── main.py             # Premium console CLI
```

---

## 2. Architecture & Design Diagrams

### System Architecture
```mermaid
graph TD
    User([CLI User Console]) --> CLI[main.py]
    CLI --> Runner[agent/runner.py]
    Runner --> Agent[agent/core_agent.py]
    Agent --> Tools[tools/ Web Search, Date, Calc]
    Agent --> MCP[mcp/ Filesystem Server]
    Runner --> DB[(SQLite Database)]
    MCP --> Reports[(Workspace Reports)]
```

### Database Entity-Relationship (ER) Diagram
```mermaid
erDiagram
    SESSIONS ||--o{ MESSAGES : "has"
    SESSIONS ||--o{ RUNS : "initiates"
    RUNS ||--o{ TOOL_CALLS : "executes"
    RUNS ||--o{ ERRORS : "encounters"
    SESSIONS ||--o{ REPORTS : "saves"

    SESSIONS {
        string id PK
        string created_at
        string meta_model_name
    }
    MESSAGES {
        int id PK
        string session_id FK
        string role
        string content
        string timestamp
    }
    RUNS {
        string run_id PK
        string session_id FK
        string started_at
        float latency_ms
        int prompt_tokens
        int completion_tokens
    }
    TOOL_CALLS {
        int id PK
        string run_id FK
        string tool_name
        string arguments
        string response
        float latency_ms
    }
    REPORTS {
        int id PK
        string session_id FK
        string file_name
        string file_path
        string format
        string created_at
    }
```

---

## 3. Installation Guide

1. Activate your virtual environment:
   ```bash
   cd adk_agent_project
   .\.venv\Scripts\Activate.ps1
   ```
2. Enter the project directory:
   ```bash
   cd smart_tech_analyst
   ```
3. Run the CLI:
   ```bash
   python main.py
   ```

---

## 4. Usage Examples

- **Research topic**: `research Python 3.13 features`
- **Audit sessions**: `sessions`
- **View chat logs**: `history session_id`
- **Convert Report to HTML**: `export session_id python313.md`
