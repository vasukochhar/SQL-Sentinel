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
    
    # Run the graph
    # We use stream to get the final state, or just invoke
    # For HITL, we typically use invoke.
    
    with st.spinner("Agent is reasoning..."):
        # We append the new message to the graph
        # Note: The graph handles persistence, but we also mirror in session_state for display
        # In a real app complexity, we might just load entirely from graph state history.
        
        # We pass ONLY the new message to the graph. The MemorySaver handles history.
        events = graph.invoke({"messages": [HumanMessage(content=prompt)]}, config=config)
        
        # Update local display state from the graph's latest state
        snapshot = graph.get_state(config)
        st.session_state.messages = snapshot.values["messages"]
        
    st.rerun()

# ---------------------------------------------------------
# INTERRUPTION HANDLING (The Safety Lock)
# ---------------------------------------------------------

# Check the current state of the graph
snapshot = graph.get_state(config)

if snapshot.next:
    # If there is a 'next' step, it means the graph is paused (likely at 'tools')
    # Let's inspect the last message to see what the tool call is.
    last_msg = snapshot.values["messages"][-1]
    
    if isinstance(last_msg, AIMessage) and last_msg.tool_calls:
        # We have a tool call pending
        tool_call = last_msg.tool_calls[0]
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        
        # Create a container for the approval UI
        st.divider()
        st.error("⚠️ RISKY ACTION DETECTED")
        st.markdown(f"**The agent wants to execute:** `{tool_name}`")
        
        # specialized display for sql_db_query
        if "query" in tool_args:
            st.code(tool_args["query"], language="sql")
        else:
            st.json(tool_args)
            
        col1, col2 = st.columns(2)
        
        if col1.button("✅ Approve Action", type="primary", use_container_width=True):
            with st.spinner("Executing..."):
                # Resume the graph by passing None. It proceeds to the 'tools' node.
                graph.invoke(None, config=config)
                
                # Refresh state
                snapshot = graph.get_state(config)
                st.session_state.messages = snapshot.values["messages"]
            st.rerun()
            
        if col2.button("❌ Reject Action", type="secondary", use_container_width=True):
             with st.spinner("Rejecting..."):
                # We need to forcefully cancel the tool call and provide feedback
                # We update the state to pretend the tool ran and returned an error/rejection
                
                rejection_msg = ToolMessage(
                    tool_call_id=tool_call["id"],
                    content="Action blocked by user. Do not attempt this query again.",
                    name=tool_name
                )
                
                # We update the state, appending this new message
                # 'as_node="tools"' tells the graph "act as if the tools node just produced this"
                graph.update_state(config, {"messages": [rejection_msg]}, as_node="tools")
                
                # Refresh state
                snapshot = graph.get_state(config)
                st.session_state.messages = snapshot.values["messages"]
             st.rerun()

