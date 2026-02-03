# 🤖 The Automated SQL (Autonomous Mode)

An **autonomous** AI agent for database management.

Unlike the previous version, this agent is **fully authorized** to execute database changes (INSERT, UPDATE, DELETE) immediately upon request.

**⚠️ WARNING: This agent has direct write access. Use with caution.**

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

- **Orchestration**: [LangGraph](https://langchain-ai.github.io/langgraph/).
- **Model**: Google Gemini Pro 1.5.
- **Persistence**: `SqliteSaver` preserves history.
- **Frontend**: [Streamlit](https://streamlit.io/) provides the chat interface.

## 🧪 Testing

1.  **Read**: Type *"Who is the author of 1984?"*.
2.  **Act**: Type *"Add a member named 'Trinity'"*.
    -   **Result**: The agent will immediately execute the SQL and confirm the addition. **No buttons required.**

## 📦 Project Structure

- `app.py`: Main Streamlit application file.
- `graph.py`: Defines the LangGraph agent, tools, and system prompts.
- `init_db.py`: Database setup script.
- `library.db`: Local SQLite database.
- `checkpoints.db`: SQLite file for storing agent state/history.
