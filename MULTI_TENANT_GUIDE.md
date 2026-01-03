# Multi-Tenant Agent System Guide

## 🏢 Overview

The Multi-Tenant Agent System provides **complete data isolation** for multiple clients/workspaces. Each tenant has:

- ✅ **Isolated Agent Registry** - Separate agents per tenant
- ✅ **Isolated Conversations** - Separate chat history per tenant
- ✅ **Isolated Storage** - Separate file system directories
- ✅ **API Key Authentication** - Unique API keys per tenant
- ✅ **Resource Limits** - Configurable limits per tenant

## 🎯 Key Concepts

### Tenant/Workspace/Realm
A **tenant** is an isolated workspace for a client/organization. Each tenant has:
- Unique ID
- Separate data storage
- Own set of agents
- Independent configuration
- API keys for access

### Data Isolation
```
tenants/
├── tenant_a/
│   ├── agents/
│   │   └── agents_registry.json  (Tenant A's agents)
│   ├── conversations/
│   └── logs/
├── tenant_b/
│   ├── agents/
│   │   └── agents_registry.json  (Tenant B's agents)
│   ├── conversations/
│   └── logs/
└── tenants.json  (Tenant metadata)
```

**Complete isolation** - Tenant A cannot see or access Tenant B's data.

## 🚀 Quick Start

### 1. Start Multi-Tenant Interface

```bash
streamlit run multi_tenant_app.py
```

### 2. Create Your First Tenant

1. Go to **"Tenants"** tab
2. Click **"Create Tenant"**
3. Fill in:
   - **Tenant Name**: e.g., "Acme Corp"
   - **Description**: e.g., "Acme Corporation workspace"
   - **Max Agents**: e.g., 100
   - **Max Queries/Day**: e.g., 10000
4. Click **"✨ Create Tenant"**
5. **Save the API Key** - it won't be shown again!

### 3. Select Tenant and Create Agents

1. Select tenant from dropdown in sidebar
2. Go to **"Create Agent"** tab
3. Create tenant-specific agents
4. Agents are isolated to this tenant only

### 4. Use the System

1. Select tenant from dropdown
2. Go to **"Chat"** tab
3. Ask questions - only this tenant's agents are used
4. All data is isolated to this tenant

## 📊 Architecture

### Multi-Tenant Flow

```
User Request
    ↓
Tenant Selection (API Key or UI)
    ↓
Load Tenant Context
    ↓
Tenant-Specific Agent Manager
    ↓
Tenant-Specific Agents
    ↓
Isolated Response & Storage
```

### Data Isolation Layers

1. **Storage Layer** - Separate directories per tenant
2. **Agent Layer** - Separate agent registries per tenant
3. **Session Layer** - Separate conversation history per tenant
4. **API Layer** - API key-based tenant identification

## 🔑 API Key Authentication

Each tenant has unique API keys for programmatic access.

### Using API Keys

```python
from tenant_manager import TenantManager
from multi_tenant_agent_manager import MultiTenantAgentManager

# Initialize tenant manager
tenant_mgr = TenantManager()

# Authenticate with API key
api_key = "tenant_abc123..."
tenant = tenant_mgr.get_tenant_by_api_key(api_key)

if tenant:
    # Load tenant-specific agent manager
    tenant_dir = tenant_mgr.get_tenant_directory(tenant.tenant_id)
    agent_mgr = MultiTenantAgentManager(
        tenant_id=tenant.tenant_id,
        storage_path=tenant_dir,
        dify_api_key=config.dify_api_key,
        dify_base_url=config.dify_base_url
    )
    
    # Use tenant's agents
    agents = agent_mgr.list_agents()
```

## 🛠️ Tenant Management

### Create Tenant

```python
from tenant_manager import TenantManager

tenant_mgr = TenantManager()

result = tenant_mgr.create_tenant(
    name="Acme Corp",
    description="Acme Corporation workspace",
    max_agents=100,
    max_queries_per_day=10000
)

if result["success"]:
    tenant_id = result["tenant_id"]
    api_key = result["api_key"]
    print(f"Tenant created: {tenant_id}")
    print(f"API Key: {api_key}")
```

### List Tenants

```python
tenants = tenant_mgr.list_tenants(active_only=True)

for tenant in tenants:
    print(f"{tenant.name} ({tenant.tenant_id})")
```

### Update Tenant

```python
result = tenant_mgr.update_tenant(
    tenant_id="acme_corp",
    max_agents=200,
    is_active=True
)
```

### Delete Tenant

```python
# Soft delete (deactivate)
result = tenant_mgr.delete_tenant("acme_corp", hard_delete=False)

# Hard delete (remove all data)
result = tenant_mgr.delete_tenant("acme_corp", hard_delete=True)
```

## 🤖 Agent Management (Per Tenant)

### Create Agent for Tenant

```python
from multi_tenant_agent_manager import MultiTenantAgentManager

# Initialize for specific tenant
agent_mgr = MultiTenantAgentManager(
    tenant_id="acme_corp",
    storage_path="tenants/acme_corp",
    dify_api_key=config.dify_api_key,
    dify_base_url=config.dify_base_url
)

# Create agent (isolated to this tenant)
result = agent_mgr.create_agent(
    name="Finance Agent",
    description="Financial analysis for Acme Corp",
    keywords=["finance", "cost", "roi"]
)
```

### List Tenant's Agents

```python
agents = agent_mgr.list_agents(active_only=True)

for agent in agents:
    print(f"{agent.name}: {agent.description}")
```

## 🔒 Security & Isolation

### What's Isolated?

1. **Agent Registry** - Each tenant has separate agents
2. **Conversations** - Chat history is tenant-specific
3. **Logs** - Separate log files per tenant
4. **API Keys** - Unique authentication per tenant
5. **File Storage** - Separate directories per tenant

### What's Shared?

1. **Static Agents** - Research, Analysis, Creative (available to all)
2. **Dify Configuration** - Shared Dify API credentials
3. **System Code** - Shared application logic

### Security Best Practices

1. **API Key Management**
   - Store API keys securely
   - Rotate keys regularly
   - Revoke compromised keys immediately

2. **Access Control**
   - Validate tenant ID before operations
   - Check API key validity
   - Enforce resource limits

3. **Data Isolation**
   - Never mix tenant data
   - Validate file paths
   - Use tenant-scoped queries

## 📈 Resource Limits

Each tenant can have configurable limits:

- **Max Agents** - Maximum number of agents
- **Max Queries/Day** - Daily query limit
- **Storage Quota** - File storage limit (future)
- **API Rate Limit** - Requests per minute (future)

### Enforcing Limits

```python
tenant = tenant_mgr.get_tenant("acme_corp")

# Check agent limit
current_agents = len(agent_mgr.list_agents())
if current_agents >= tenant.max_agents:
    print("Agent limit reached!")

# Check query limit
queries_today = get_query_count(tenant.tenant_id)
if queries_today >= tenant.max_queries_per_day:
    print("Query limit reached!")
```

## 🌐 Use Cases

### 1. SaaS Platform
- Each customer is a tenant
- Isolated data and agents
- Per-tenant billing based on usage

### 2. Enterprise Departments
- Each department is a tenant
- Separate agents per department
- Department-specific data isolation

### 3. Multi-Brand Organization
- Each brand is a tenant
- Brand-specific agents
- Isolated brand data

### 4. Development Environments
- Dev, Staging, Prod as tenants
- Isolated testing environments
- Safe experimentation per environment

## 🔄 Migration from Single-Tenant

### Step 1: Create Default Tenant

```python
tenant_mgr = TenantManager()

result = tenant_mgr.create_tenant(
    name="Default Workspace",
    description="Migrated from single-tenant setup"
)

default_tenant_id = result["tenant_id"]
```

### Step 2: Move Existing Agents

```python
# Copy agents_registry.json to tenant directory
import shutil

source = "agents_registry.json"
dest = f"tenants/{default_tenant_id}/agents/agents_registry.json"

shutil.copy(source, dest)
```

### Step 3: Update Application

Use `multi_tenant_app.py` instead of `dynamic_app.py`

## 📊 Monitoring & Analytics

### Tenant Statistics

```python
# Overall stats
stats = tenant_mgr.get_tenant_stats()
print(f"Total tenants: {stats['total_tenants']}")
print(f"Active tenants: {stats['active_tenants']}")

# Per-tenant stats
agent_stats = agent_mgr.get_agent_stats()
print(f"Tenant: {agent_stats['tenant_id']}")
print(f"Agents: {agent_stats['active_agents']}")
```

### Query Tracking

Track queries per tenant for billing/analytics:

```python
# Increment query count
query_count[tenant_id] = query_count.get(tenant_id, 0) + 1

# Check limits
if query_count[tenant_id] > tenant.max_queries_per_day:
    raise Exception("Query limit exceeded")
```

## 🚀 Advanced Features

### Custom Tenant Metadata

```python
result = tenant_mgr.create_tenant(
    name="Acme Corp",
    description="Acme workspace",
    metadata={
        "industry": "Technology",
        "region": "US-West",
        "tier": "Enterprise",
        "contact_email": "admin@acme.com"
    }
)
```

### Multiple API Keys per Tenant

```python
# Generate new API key
result = tenant_mgr.generate_new_api_key("acme_corp")
new_key = result["api_key"]

# Revoke old API key
tenant_mgr.revoke_api_key("acme_corp", old_key)
```

### Tenant-Specific Configuration

Each tenant can have custom settings:

```python
tenant.metadata["custom_settings"] = {
    "theme": "dark",
    "language": "en",
    "timezone": "America/Los_Angeles"
}
```

## 📝 Best Practices

1. **Always Validate Tenant Context**
   ```python
   if not tenant_id:
       raise Exception("Tenant ID required")
   ```

2. **Use Tenant-Scoped Paths**
   ```python
   path = tenant_mgr.get_tenant_directory(tenant_id)
   # Always use this path for tenant operations
   ```

3. **Log Tenant Operations**
   ```python
   logger.info(f"Operation for tenant: {tenant_id}")
   ```

4. **Enforce Resource Limits**
   ```python
   if current_usage > tenant.max_limit:
       raise Exception("Limit exceeded")
   ```

5. **Regular Cleanup**
   ```python
   # Clean up inactive tenants
   # Archive old conversations
   # Monitor storage usage
   ```

## 🎯 Summary

**Multi-Tenant System provides:**

- ✅ **Complete Data Isolation** - Tenant data never mixes
- ✅ **Scalable Architecture** - Support unlimited tenants
- ✅ **Flexible Configuration** - Per-tenant settings
- ✅ **API Key Authentication** - Secure access control
- ✅ **Resource Management** - Configurable limits
- ✅ **Easy Migration** - From single to multi-tenant

**Perfect for:**
- SaaS platforms
- Enterprise deployments
- Multi-brand organizations
- Development environments

**Architecture maintained:**
- ✅ Dify as Agent Builder
- ✅ LangGraph as Orchestrator
- ✅ Full tenant isolation
