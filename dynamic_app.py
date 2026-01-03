"""
Enhanced Streamlit Web Interface with Dynamic Agent Creation
Dify as Agent Builder | LangGraph as Orchestrator
"""
import streamlit as st
from dynamic_agent_system import DynamicDifyLangGraphSystem
from dynamic_agent_manager import DynamicAgentManager
from config import config
import time

st.set_page_config(
    page_title="Dify-LangGraph Agent System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


def initialize_session_state():
    """Initialize session state variables"""
    if 'system' not in st.session_state:
        st.session_state.system = DynamicDifyLangGraphSystem()
    
    if 'agent_manager' not in st.session_state:
        st.session_state.agent_manager = DynamicAgentManager(
            dify_api_key=config.dify_api_key,
            dify_base_url=config.dify_base_url
        )
    
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'query_count' not in st.session_state:
        st.session_state.query_count = 0
    
    if 'show_agent_creator' not in st.session_state:
        st.session_state.show_agent_creator = False


def render_sidebar():
    """Render sidebar with agent information and creation"""
    st.sidebar.title("🤖 Agent System")
    
    # Agent creation button
    st.sidebar.markdown("---")
    if st.sidebar.button("➕ Create New Agent", use_container_width=True, type="primary"):
        st.session_state.show_agent_creator = True
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("Available Agents")
    
    agents_info = st.session_state.system.get_available_agents()
    agent_count = st.session_state.system.get_agent_count()
    
    st.sidebar.info(f"**Total:** {agent_count['total']} agents\n\n"
                   f"**Static:** {agent_count['static']} | **Dynamic:** {agent_count['dynamic']}")
    
    for agent_key, info in agents_info.items():
        with st.sidebar.expander(f"{'✅' if info['available'] else '❌'} {info['name']}"):
            st.write(f"**Description:** {info['description']}")
            st.write(f"**Keywords:** {info['keywords']}")
            st.write(f"**Status:** {'Available' if info['available'] else 'Not Configured'}")
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("Statistics")
    st.sidebar.metric("Queries Processed", st.session_state.query_count)
    
    if st.sidebar.button("🔄 Reload Agents", use_container_width=True):
        st.session_state.system.reload_agents()
        st.sidebar.success("Agents reloaded!")
        st.rerun()
    
    if st.sidebar.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.session_state.query_count = 0
        st.rerun()


def render_agent_creator():
    """Render agent creation form"""
    st.markdown("### ➕ Create New Agent")
    st.markdown("**Create a custom agent with just 3 inputs - Dify ID is automatically allocated!**")
    
    st.info("💡 **How it works:**\n"
            "1. Enter agent name, description, and keywords\n"
            "2. System automatically generates a unique Dify ID\n"
            "3. Agent is immediately available for use\n"
            "4. No manual configuration needed!")
    
    with st.form("agent_creator_form"):
        agent_name = st.text_input(
            "Agent Name *",
            placeholder="e.g., Translation Agent, Code Review Agent",
            help="Give your agent a descriptive name"
        )
        
        description = st.text_area(
            "Description *",
            placeholder="What does this agent do?",
            help="Describe the agent's purpose and capabilities",
            height=100
        )
        
        keywords_input = st.text_input(
            "Keywords *",
            placeholder="translate, language, convert",
            help="Enter keywords separated by commas. These determine when the agent is selected."
        )
        
        st.markdown("---")
        st.markdown("**Example Keywords:**")
        st.markdown("- Translation: `translate, language, convert, interpret`")
        st.markdown("- Code Review: `code, review, bug, refactor, quality`")
        st.markdown("- Summarization: `summarize, summary, tldr, brief, condense`")
        
        col_submit, col_cancel = st.columns([1, 1])
        
        with col_submit:
            submit = st.form_submit_button("✨ Create Agent", use_container_width=True, type="primary")
        
        with col_cancel:
            cancel = st.form_submit_button("❌ Cancel", use_container_width=True)
    
    if cancel:
        st.session_state.show_agent_creator = False
        st.rerun()
    
    if submit:
        if not agent_name or not description or not keywords_input:
            st.error("❌ Please fill in all required fields (marked with *)")
        else:
            keywords = [k.strip().lower() for k in keywords_input.split(',') if k.strip()]
            
            if not keywords:
                st.error("❌ Please provide at least one keyword")
            else:
                with st.spinner("🔄 Creating agent with auto-generated Dify ID..."):
                    result = st.session_state.agent_manager.create_agent(
                        name=agent_name,
                        description=description,
                        keywords=keywords
                    )
                
                if result["success"]:
                    st.success(f"✅ {result['message']}")
                    st.info(f"**Agent ID:** `{result['agent_id']}`")
                    st.info(f"**Auto-generated Dify ID:** `{result['agent']['dify_app_id']}`")
                    
                    # Reload agents
                    st.session_state.system.reload_agents()
                    
                    st.balloons()
                    time.sleep(2)
                    st.session_state.show_agent_creator = False
                    st.rerun()
                else:
                    st.error(f"❌ {result.get('error')}")


def render_agent_list():
    """Render list of all agents"""
    st.markdown("### 📋 All Agents")
    
    agents = st.session_state.agent_manager.list_agents(active_only=False)
    
    if not agents:
        st.info("No dynamic agents created yet. Click '➕ Create New Agent' to get started!")
        return
    
    for agent in agents:
        with st.expander(f"{'✅' if agent.is_active else '❌'} {agent.name}"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**ID:** `{agent.agent_id}`")
                st.write(f"**Description:** {agent.description}")
                st.write(f"**Keywords:** {', '.join(agent.keywords)}")
                if agent.dify_app_id:
                    st.write(f"**Dify App ID:** `{agent.dify_app_id}`")
                st.write(f"**Created:** {agent.created_at}")
                st.write(f"**Status:** {'Active' if agent.is_active else 'Inactive'}")
            
            with col2:
                if agent.is_active:
                    if st.button("🚫 Deactivate", key=f"deactivate_{agent.agent_id}"):
                        result = st.session_state.agent_manager.delete_agent(agent.agent_id, soft_delete=True)
                        if result["success"]:
                            st.success("Agent deactivated")
                            st.session_state.system.reload_agents()
                            st.rerun()
                else:
                    if st.button("✅ Activate", key=f"activate_{agent.agent_id}"):
                        result = st.session_state.agent_manager.update_agent(agent.agent_id, is_active=True)
                        if result["success"]:
                            st.success("Agent activated")
                            st.session_state.system.reload_agents()
                            st.rerun()




def render_chat_interface():
    """Render main chat interface"""
    st.title("🤖 Dify-LangGraph Multi-Agent System")
    st.markdown("**Dify as Agent Builder | LangGraph as Orchestration Brain**")
    
    # Tab navigation
    tab1, tab2, tab3 = st.tabs(["💬 Chat", "➕ Create Agent", "📋 Manage Agents"])
    
    with tab1:
        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                
                # Show agent information for assistant messages
                if message["role"] == "assistant" and "agents_used" in message:
                    agents_display = message.get("agents_used_display", "Unknown")
                    
                    if message.get("success", False):
                        st.success(f"🤖 **Agents Used:** {agents_display}")
                    else:
                        st.error(f"❌ **Error:** {message.get('error', 'Unknown error')}")
        
        # Chat input
        if prompt := st.chat_input("Type your question or request..."):
            process_query(prompt)
            st.rerun()
    
    with tab2:
        render_agent_creator()
    
    with tab3:
        render_agent_list()


def process_query(prompt: str):
    """Process a user query"""
    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })
    
    # Process with system
    result = st.session_state.system.process_query(prompt, verbose=False)
    
    # Add assistant message to history
    st.session_state.messages.append({
        "role": "assistant",
        "content": result['response'],
        "agents_used": result.get('agents_used', []),
        "agents_used_display": result.get('agents_used_display', 'Unknown'),
        "success": result['success'],
        "error": result.get('error')
    })
    
    # Increment query count
    st.session_state.query_count += 1


def main():
    """Main application"""
    initialize_session_state()
    render_sidebar()
    render_chat_interface()


if __name__ == "__main__":
    main()
