# 🤖 Smart Tech Analyst Agent
> **A Production-Ready, Modular Educational AI Agent Framework built with Google ADK (Agent Development Kit)**

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg?style=flat-square&logo=python)](https://www.python.org/)
[![Google ADK](https://img.shields.io/badge/Google%20ADK-Enabled-green.svg?style=flat-square)](https://github.com/google/adk)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-orange.svg?style=flat-square)](https://opensource.org/licenses/Apache-2.0)
[![Model Context Protocol](https://img.shields.io/badge/MCP-Filesystem-cyan.svg?style=flat-square)](https://modelcontextprotocol.io)

Smart Tech Analyst is an educational AI Research Agent designed to demonstrate production-grade, modular software engineering patterns. Built on top of **Google ADK**, it goes beyond simple API chatbots by decoupling configurations, prompts, and database transactions into robust, testable modules.

---

## 🌟 Key Features

* **🧩 Clean Modular Architecture**: Strict separation of concerns across configurations, database transactions, prompts, tools, and agent logic.
* **🛡️ Sandboxed Security**: Path traversal protection module ensuring all file reads/writes remain isolated inside the workspace sandbox.
* **📂 Model Context Protocol (MCP)**: Dynamic filesystem interaction utilizing the official open-source `@modelcontextprotocol/server-filesystem` server.
* **📊 Relational SQLite Telemetry**: Automatically records sessions, message histories, run latency metrics, and API token counts.
* **📝 Formatter Pipeline**: Gracefully parses raw Markdown agent results into responsive, styled HTML reports.
* **💻 Developer Console CLI**: Interactive CLI supporting sessions management (`sessions`, `history`, `export`, `delete`, `clear`).

---

## 🗺️ System Architecture

### 🔄 Request Flow
```mermaid
graph TD
    User([🖥️ CLI Console]) -->|1. Inquire| CLI[main.py]
    CLI -->|2. Execute Run| Runner[agent/runner.py]
    Runner -->|3. Route Query| Agent[agent/core_agent.py]
    Agent -->|4. Fetch Web| DDG[tools/web_search.py]
    Agent -->|5. Write Reports| MCP[mcp_integration/mcp_client.py]
    MCP -->|6. Sandbox Operations| WS[(📁 workspace/reports/)]
    Runner -->|7. Audit Logs| DB[(🗄️ SQLite Database)]
```

### 🗄️ Database Entity-Relationship (ER) Schema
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

## 📂 Project Organization

```
smart_tech_analyst/
├── config/              # Centralized settings & Pydantic config
├── database/            # Relational SQLite database layer
├── agent/               # Google ADK agent assembly & runner metrics logger
├── prompts/             # Text prompts decoupled from code (.txt)
├── tools/               # Independent plugins (Search, Math, Date, Workspace)
├── mcp_integration/     # Model Context Protocol filesystem client
├── services/            # Markdown-to-HTML parser pipeline
├── utils/               # Path validation & sandbox protection helper
├── workspace/           # Safe folder containing generated Markdown & HTML reports
├── logs/                # Persistent execution log files
└── main.py              # CLI Console loop entry point
```

---

## ⚡ Quick Start

### 1. Prerequisites
Ensure you have **Python 3.12+** and **NodeJS/npm** (needed to run MCP server via `npx`).

### 2. Installation
Kích hoạt môi trường ảo của bạn và cài đặt các thư viện cần thiết:
```bash
# Di chuyển tới thư mục gốc chứa venv
cd adk_agent_project
.\.venv\Scripts\Activate.ps1

# Đi tới thư mục dự án
cd smart_tech_analyst
```

### 3. Cấu hình môi trường
Tạo file `.env` tại thư mục `smart_tech_analyst/` và điền khóa API của bạn:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
MODEL_NAME=gemini-3.1-flash-lite
TEMPERATURE=0.2
```

### 4. Khởi chạy Console
```bash
python main.py
```

---

## 🎮 Command Usage

Khi console khởi động, hãy sử dụng các lệnh dưới đây để tương tác:

| Command | Usage | Description |
| :--- | :--- | :--- |
| `research` | `research <topic>` | Khởi chạy tìm kiếm mạng đa luồng và tạo báo cáo markdown tự động |
| `sessions` | `sessions` | Liệt kê tất cả các phiên hội thoại trong SQLite Database |
| `history` | `history <session_id>` | Xem lại lịch sử chat đầy đủ của phiên đó |
| `export` | `export <session_id> <file_name.md>` | Render file báo cáo Markdown thành file HTML có giao diện đẹp mắt |
| `delete` | `delete <session_id>` | Xóa phiên hội thoại đó và toàn bộ dữ liệu liên quan trong DB |
| `clear` | `clear` | Xóa sạch màn hình Terminal |
| `exit` | `exit` | Thoát ứng dụng |
