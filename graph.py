from typing import Annotated, Literal
from typing_extensions import TypedDict

from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, BaseMessage
from langgraph.graph import StateGraph, END, START
from langgraph.prebuilt import ToolNode, tools_condition
from dotenv import load_dotenv
from langgraph.checkpoint.sqlite import SqliteSaver

# Load environment variables
load_dotenv()

# 1. Setup Database and LLM
# Check for API Key
import os
if not os.environ.get("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY not found in environment variables. Please check your .env file.")

db = SQLDatabase.from_uri("sqlite:///library.db")
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
toolkit = SQLDatabaseToolkit(db=db, llm=llm)
tools = toolkit.get_tools()

# ... (Prompts and node definitions remain the same) ...
RISKY_SYSTEM_PROMPT = """You are the Library Manager. 
You are authorized to make changes to the database.
Supported actions: INSERT (add books/members), UPDATE (change status), DELETE (remove items).
GUIDELINES:
1. Always verify the table schema before writing a query.
2. For DELETE/UPDATE, ensure your WHERE clause is specific to avoid data loss.
3. Output only the SQL query to be executed via the tool.
"""

# 3. State Definition
class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# 4. Define the Agent Node
def agent_node(state: State):
    # This is a simple ReAct style node
    # We prepend the system prompt to the history
    messages = [SystemMessage(content=RISKY_SYSTEM_PROMPT)] + state["messages"]
    response = llm.bind_tools(tools).invoke(messages)
    return {"messages": [response]}

# 5. Build the Graph
builder = StateGraph(State)

builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")

# CRITICAL: Interruption logic & Persistence
# We switch to SqliteSaver for production-grade persistence
memory = SqliteSaver.from_conn_string("checkpoints.db")
graph = builder.compile(
    checkpointer=memory,
    # interrupt_before=["tools"]  <-- REMOVED FOR AUTOMATIC MODE
)
