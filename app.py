import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from graph import graph

st.set_page_config(page_title="The SQL Sentinel", page_icon="🛡️")

st.title("🛡️ The SQL Sentinel")
st.caption("A Safe Agentic Interface for Database Management")

# Sidebar
st.sidebar.header("Configuration")
st.sidebar.markdown("---")
st.sidebar.info(
    "Use this interface to manage the Library Database. "
    "Risky actions (INSERT, UPDATE, DELETE) will trigger a safety lock."
)

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# We need a constant thread_id to persist state across re-runs
thread_id = "1"
config = {"configurable": {"thread_id": thread_id}}

# Display Chat History
for msg in st.session_state.messages:
    if isinstance(msg, HumanMessage):
        st.chat_message("user").write(msg.content)
    elif isinstance(msg, AIMessage):
        st.chat_message("assistant").write(msg.content)
        # If there were tool calls, we can show them or hide them. 
        # For this demo, let's keep it clean, but maybe show an indicator.
    elif isinstance(msg, ToolMessage):
        with st.expander(f"Tool Result: {msg.name}"):
            st.code(msg.content)

# Input
if prompt := st.chat_input("What would you like to do?"):
    # Add user message to state
    st.session_state.messages.append(HumanMessage(content=prompt))
    st.chat_message("user").write(prompt)
    
    with st.spinner("Agent is working..."):
        # We pass ONLY the new message to the graph. The MemorySaver handles history.
        # Since we removed interrupt_before, this will run to completion.
        events = graph.invoke({"messages": [HumanMessage(content=prompt)]}, config=config)
        
        # Update local display state from the graph's latest state
        snapshot = graph.get_state(config)
        st.session_state.messages = snapshot.values["messages"]
        
    st.rerun()

