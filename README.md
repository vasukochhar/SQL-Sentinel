# 🛡️ The SQL Sentinel

A safe, Human-in-the-Loop (HITL) agentic interface for database management.

This application allows an AI agent to perform "Risky" database operations (INSERT, UPDATE, DELETE) but enforces a strict safety lock: **No modification occurs without explicit human approval via the UI.**

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+
- A Google Cloud Project with Gemini API enabled.

### 2. Installation

Clone the repository and install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configuration

Create a `.env` file in the root directory and add your Google API Key:

```env
GOOGLE_API_KEY=your_api_key_here
```

### 4. Initialization

Initialize the SQLite database with seed data:

```bash
python init_db.py
```

### 5. Running the App

Start the Streamlit interface:

```bash
streamlit run app.py
```

Visit `http://localhost:8501` in your browser.

## 🏗️ Architecture

- **Orchestration**: [LangGraph](https://langchain-ai.github.io/langgraph/) manages the agent's state and interruption logic.
- **Safety**: The graph is configured with `interrupt_before=["tools"]`. This pauses execution exactly when the agent decides to call a tool (like `sql_db_query`).
- **Persistence**: Usage of `SqliteSaver` ensures that conversation history and pending approval states are preserved even if the application restarts.
- **Frontend**: [Streamlit](https://streamlit.io/) provides the chat interface and the "Approve/Reject" controls.

## 🧪 Testing Safety

1.  **Read-Only (Safe)**: Type *"Who is the author of 1984?"*. The agent is authorized to answer immediately (though in strict mode, it may still ask for approval to read).
2.  **Modification (Risky)**: Type *"Add a member named 'Neo'"*.
    -   **Expected Result**: A red alert `⚠️ RISKY ACTION DETECTED`.
    -   **Action**: You must click "Approve" for the data to be inserted.
    -   **Rejection**: If you click "Reject", the tool call is cancelled, and the agent is informed of the denial.

## 📦 Project Structure

- `app.py`: Main Streamlit application file.
- `graph.py`: Defines the LangGraph agent, tools, and system prompts.
- `init_db.py`: Database setup script.
- `library.db`: Local SQLite database.
- `checkpoints.db`: SQLite file for storing agent state/history.
