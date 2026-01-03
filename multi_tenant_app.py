"""
Multi-Tenant Streamlit Web Interface
Complete tenant/workspace isolation with data filtering
"""
import streamlit as st
from tenant_manager import TenantManager
from multi_tenant_agent_manager import MultiTenantAgentManager
from agents import DynamicAgent
from orchestrator.dynamic_brain import DynamicLangGraphBrain
from config import config
import time

st.set_page_config(
    page_title="Multi-Tenant Agent System",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)


def initialize_session_state():
    """Initialize session state variables"""
    if 'tenant_manager' not in st.session_state:
        st.session_state.tenant_manager = TenantManager()
    
    if 'current_tenant_id' not in st.session_state:
        st.session_state.current_tenant_id = None
    
    if 'agent_manager' not in st.session_state:
        st.session_state.agent_manager = None
    
    if 'brain' not in st.session_state:
        st.session_state.brain = None
    
    if 'messages' not in st.session_state:
        st.session_state.messages = {}
    
    if 'query_count' not in st.session_state:
        st.session_state.query_count = {}


def render_tenant_selector():
    """Render tenant selection in sidebar"""
    st.sidebar.title("🏢 Multi-Tenant System")
    st.sidebar.markdown("---")
    
    # Get all active tenants
    tenants = st.session_state.tenant_manager.list_tenants(active_only=True)
    
    if not tenants:
        st.sidebar.warning("No tenants available. Create one first!")
        return None
    
    # Tenant selection
    tenant_options = {t.tenant_id: f"{t.name} ({t.tenant_id})" for t in tenants}
    
    selected_tenant_id = st.sidebar.selectbox(
        "Select Workspace/Tenant",
        options=list(tenant_options.keys()),
        format_func=lambda x: tenant_options[x],
        key="tenant_selector"
    )
    
    # Show tenant info
    if selected_tenant_id:
        tenant = st.session_state.tenant_manager.get_tenant(selected_tenant_id)
        with st.sidebar.expander("📊 Tenant Info", expanded=False):
            st.write(f"**Name:** {tenant.name}")
            st.write(f"**ID:** {tenant.tenant_id}")
            st.write(f"**Max Agents:** {tenant.max_agents}")
            st.write(f"**Max Queries/Day:** {tenant.max_queries_per_day}")
            st.write(f"**Created:** {tenant.created_at[:10]}")
    
    return selected_tenant_id


def load_tenant_context(tenant_id: str):
    """Load tenant-specific context"""
    if st.session_state.current_tenant_id != tenant_id:
        tenant = st.session_state.tenant_manager.get_tenant(tenant_id)
        tenant_dir = st.session_state.tenant_manager.get_tenant_directory(tenant_id)
        
        # Initialize tenant-specific agent manager
        st.session_state.agent_manager = MultiTenantAgentManager(
            tenant_id=tenant_id,
            storage_path=tenant_dir,
            dify_api_key=config.dify_api_key,
            dify_base_url=config.dify_base_url
        )
        
        # Initialize tenant-specific brain
        st.session_state.brain = DynamicLangGraphBrain(
            dify_api_key=config.dify_api_key,
            dify_base_url=config.dify_base_url
        )
        
        # Load tenant's dynamic agents
        for agent_config in st.session_state.agent_manager.list_agents(active_only=True):
            if agent_config.dify_app_id:
                agent = DynamicAgent(
                    agent_id=agent_config.agent_id,
                    agent_name=agent_config.name,
                    description=agent_config.description,
                    keywords=agent_config.keywords,
                    dify_app_id=agent_config.dify_app_id
                )
                st.session_state.brain.agents[agent_config.agent_id] = agent
        
        # Initialize tenant-specific messages
        if tenant_id not in st.session_state.messages:
            st.session_state.messages[tenant_id] = []
        
        if tenant_id not in st.session_state.query_count:
            st.session_state.query_count[tenant_id] = 0
        
        st.session_state.current_tenant_id = tenant_id


def render_tenant_management():
    """Render tenant management interface"""
    st.markdown("### 🏢 Tenant Management")
    
    tab1, tab2 = st.tabs(["Create Tenant", "Manage Tenants"])
    
    with tab1:
        st.markdown("**Create a new workspace/tenant with isolated data**")
        
        with st.form("create_tenant_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                tenant_name = st.text_input("Tenant Name *", placeholder="e.g., Acme Corp")
                description = st.text_area("Description *", placeholder="Workspace description")
            
            with col2:
                max_agents = st.number_input("Max Agents", min_value=1, value=100)
                max_queries = st.number_input("Max Queries/Day", min_value=100, value=10000)
            
            submit = st.form_submit_button("✨ Create Tenant", type="primary")
            
            if submit:
                if not tenant_name or not description:
                    st.error("❌ Please fill in all required fields")
                else:
                    with st.spinner("Creating tenant..."):
                        result = st.session_state.tenant_manager.create_tenant(
                            name=tenant_name,
                            description=description,
                            max_agents=max_agents,
                            max_queries_per_day=max_queries
                        )
                    
                    if result["success"]:
                        st.success(f"✅ {result['message']}")
                        st.info(f"**Tenant ID:** `{result['tenant_id']}`")
                        st.info(f"**API Key:** `{result['api_key']}`")
                        st.warning("⚠️ Save the API key securely - it won't be shown again!")
                        st.balloons()
                        time.sleep(2)
                        st.rerun()
                    else:
                        st.error(f"❌ {result.get('error')}")
    
    with tab2:
        tenants = st.session_state.tenant_manager.list_tenants(active_only=False)
        
        if not tenants:
            st.info("No tenants created yet.")
        else:
            for tenant in tenants:
                with st.expander(f"{'✅' if tenant.is_active else '❌'} {tenant.name}"):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**ID:** `{tenant.tenant_id}`")
                        st.write(f"**Description:** {tenant.description}")
                        st.write(f"**Max Agents:** {tenant.max_agents}")
                        st.write(f"**Max Queries/Day:** {tenant.max_queries_per_day}")
                        st.write(f"**Created:** {tenant.created_at}")
                        st.write(f"**Status:** {'Active' if tenant.is_active else 'Inactive'}")
                    
                    with col2:
                        if tenant.is_active:
                            if st.button("🚫 Deactivate", key=f"deactivate_{tenant.tenant_id}"):
                                result = st.session_state.tenant_manager.delete_tenant(
                                    tenant.tenant_id, hard_delete=False
                                )
                                if result["success"]:
                                    st.success("Tenant deactivated")
                                    st.rerun()


def render_agent_creator():
    """Render agent creation form for current tenant"""
    if not st.session_state.current_tenant_id:
        st.warning("Please select a tenant first")
        return
    
    st.markdown("### ➕ Create Agent")
    st.markdown(f"**Creating agent for tenant: {st.session_state.current_tenant_id}**")
    
    with st.form("agent_creator_form"):
        agent_name = st.text_input("Agent Name *", placeholder="e.g., Translation Agent")
        description = st.text_area("Description *", placeholder="What does this agent do?")
        keywords_input = st.text_input("Keywords *", placeholder="translate, language, convert")
        
        submit = st.form_submit_button("✨ Create Agent", type="primary")
        
        if submit:
            if not agent_name or not description or not keywords_input:
                st.error("❌ Please fill in all required fields")
            else:
                keywords = [k.strip().lower() for k in keywords_input.split(',') if k.strip()]
                
                if not keywords:
                    st.error("❌ Please provide at least one keyword")
                else:
                    with st.spinner("Creating agent..."):
                        result = st.session_state.agent_manager.create_agent(
                            name=agent_name,
                            description=description,
                            keywords=keywords
                        )
                    
                    if result["success"]:
                        st.success(f"✅ {result['message']}")
                        st.info(f"**Agent ID:** `{result['agent_id']}`")
                        st.info(f"**Dify ID:** `{result['agent']['dify_app_id']}`")
                        
                        # Reload tenant context
                        load_tenant_context(st.session_state.current_tenant_id)
                        
                        st.balloons()
                        time.sleep(2)
                        st.rerun()
                    else:
                        st.error(f"❌ {result.get('error')}")


def render_chat_interface():
    """Render chat interface for current tenant"""
    if not st.session_state.current_tenant_id:
        st.warning("Please select a tenant to start chatting")
        return
    
    tenant_id = st.session_state.current_tenant_id
    messages = st.session_state.messages.get(tenant_id, [])
    
    # Display chat messages
    for message in messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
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


def process_query(prompt: str):
    """Process a user query for current tenant"""
    tenant_id = st.session_state.current_tenant_id
    
    # Add user message
    st.session_state.messages[tenant_id].append({
        "role": "user",
        "content": prompt
    })
    
    # Process with tenant's brain
    result = st.session_state.brain.process_query(prompt, context=None)
    
    # Add assistant message
    st.session_state.messages[tenant_id].append({
        "role": "assistant",
        "content": result.response if result.success else "An error occurred",
        "agents_used": result.agents_used if result.success else [],
        "agents_used_display": " → ".join(result.agents_used) if result.success else "None",
        "success": result.success,
        "error": result.error
    })
    
    # Increment query count
    st.session_state.query_count[tenant_id] = st.session_state.query_count.get(tenant_id, 0) + 1


def render_sidebar_stats():
    """Render statistics in sidebar"""
    if st.session_state.current_tenant_id:
        st.sidebar.markdown("---")
        st.sidebar.subheader("📊 Statistics")
        
        tenant_id = st.session_state.current_tenant_id
        query_count = st.session_state.query_count.get(tenant_id, 0)
        
        if st.session_state.agent_manager:
            stats = st.session_state.agent_manager.get_agent_stats()
            st.sidebar.metric("Agents", stats['active_agents'])
        
        st.sidebar.metric("Queries", query_count)
        
        if st.sidebar.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages[tenant_id] = []
            st.session_state.query_count[tenant_id] = 0
            st.rerun()


def main():
    """Main application"""
    initialize_session_state()
    
    st.title("🏢 Multi-Tenant Agent System")
    st.markdown("**Complete workspace isolation with tenant-specific agents and data**")
    
    # Tenant selector in sidebar
    selected_tenant_id = render_tenant_selector()
    
    # Load tenant context if selected
    if selected_tenant_id:
        load_tenant_context(selected_tenant_id)
        render_sidebar_stats()
    
    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs(["💬 Chat", "➕ Create Agent", "📋 Manage Agents", "🏢 Tenants"])
    
    with tab1:
        render_chat_interface()
    
    with tab2:
        render_agent_creator()
    
    with tab3:
        if st.session_state.current_tenant_id and st.session_state.agent_manager:
            st.markdown("### 📋 Tenant Agents")
            agents = st.session_state.agent_manager.list_agents(active_only=False)
            
            if not agents:
                st.info("No agents created for this tenant yet.")
            else:
                for agent in agents:
                    with st.expander(f"{'✅' if agent.is_active else '❌'} {agent.name}"):
                        st.write(f"**ID:** `{agent.agent_id}`")
                        st.write(f"**Description:** {agent.description}")
                        st.write(f"**Keywords:** {', '.join(agent.keywords)}")
                        st.write(f"**Dify ID:** `{agent.dify_app_id}`")
        else:
            st.warning("Please select a tenant first")
    
    with tab4:
        render_tenant_management()


if __name__ == "__main__":
    main()
