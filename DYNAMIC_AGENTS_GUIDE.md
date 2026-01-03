# Dynamic Agent Creation Guide

## 🚀 Overview

The Dynamic Agent system allows you to create and manage agents with **minimal effort**. The system automatically handles Dify app creation and ID allocation, maintaining the **Dify as Agent Builder + LangGraph as Orchestrator** architecture.

## ✨ Key Features

- **Automatic Dify ID Allocation**: No manual configuration needed
- **Minimal User Effort**: Create agents in seconds with simple CLI
- **Persistent Storage**: Agents are saved and automatically loaded
- **Seamless Integration**: Works with existing LangGraph orchestration
- **Keyword-Based Selection**: Agents are intelligently selected based on query keywords
- **Full CRUD Operations**: Create, Read, Update, Delete agents easily

## 🎯 Quick Start

### Create Your First Dynamic Agent

```bash
python agent_creator.py
```

Then select option 1 and follow the prompts:

1. **Agent Name**: e.g., "Translation Agent"
2. **Description**: e.g., "Translates text between languages"
3. **Keywords**: e.g., "translate, translation, language"

That's it! The system will:
- ✅ Create a Dify app automatically
- ✅ Allocate a unique agent ID
- ✅ Save the agent configuration
- ✅ Make it available immediately

### Use Your Dynamic Agent

```python
from dynamic_agent_system import DynamicDifyLangGraphSystem

# Initialize system (loads all agents automatically)
system = DynamicDifyLangGraphSystem()

# Use your agent
result = system.process_query("Translate 'hello' to Spanish")
print(result['response'])
```

## 📋 Agent Creator CLI

### Main Menu Options

1. **Create New Agent (Auto Dify)** - Create agent with automatic Dify app creation
2. **Register Existing Dify Agent** - Import an agent you created manually in Dify
3. **List All Agents** - View all agents and their status
4. **View Statistics** - See agent counts and keyword distribution
5. **Delete Agent** - Deactivate or permanently delete an agent

### Example: Creating a Code Review Agent

```bash
$ python agent_creator.py

# Select option 1
Agent Name: Code Review Agent
Agent Description: Reviews code for bugs, style, and best practices
Keywords: code, review, bug, style, refactor, quality

# Agent created with ID: code_review_agent
# Dify App ID: app-xyz123...
```

## 🔧 Programmatic Usage

### Create Agent via Code

```python
from dynamic_agent_manager import DynamicAgentManager
from config import config

# Initialize manager
manager = DynamicAgentManager(
    dify_api_key=config.dify_api_key,
    dify_base_url=config.dify_base_url
)

# Create agent
result = manager.create_agent(
    name="Summarization Agent",
    description="Summarizes long texts into concise summaries",
    keywords=["summarize", "summary", "tldr", "brief"],
    auto_create_dify=True
)

if result["success"]:
    print(f"Agent created: {result['agent_id']}")
```

### Register Existing Dify Agent

```python
result = manager.register_existing_dify_agent(
    dify_app_id="app-existing123",
    name="My Custom Agent",
    description="Agent I created in Dify",
    keywords=["custom", "special"]
)
```

### List and Manage Agents

```python
# List all active agents
agents = manager.list_agents(active_only=True)
for agent in agents:
    print(f"{agent.name}: {agent.description}")

# Get specific agent
agent = manager.get_agent("code_review_agent")

# Update agent
manager.update_agent(
    agent_id="code_review_agent",
    keywords=["code", "review", "bug", "security"]
)

# Delete agent (soft delete - deactivate)
manager.delete_agent("code_review_agent", soft_delete=True)
```

## 🏗️ Architecture

### How It Works

```
User Request
    ↓
Dynamic Agent Creator
    ↓
Automatic Dify App Creation ← Dify API
    ↓
Agent Configuration Storage → agents_registry.json
    ↓
Dynamic LangGraph Brain (loads agents)
    ↓
Agent Selection (keyword-based)
    ↓
Dify Agent Execution
    ↓
Response
```

### Components

1. **DynamicAgentManager** (`dynamic_agent_manager.py`)
   - Manages agent lifecycle
   - Handles Dify API integration
   - Persists agent configurations

2. **DynamicAgent** (`agents/dynamic_agent.py`)
   - Runtime agent class
   - Inherits from BaseDifyAgent
   - Maintains Dify integration

3. **DynamicLangGraphBrain** (`orchestrator/dynamic_brain.py`)
   - Enhanced orchestrator
   - Loads static + dynamic agents
   - Intelligent agent selection

4. **Agent Creator CLI** (`agent_creator.py`)
   - User-friendly interface
   - Interactive agent creation
   - Management operations

## 📊 Agent Storage

Agents are stored in `agents_registry.json`:

```json
{
  "translation_agent": {
    "agent_id": "translation_agent",
    "name": "Translation Agent",
    "description": "Translates text between languages",
    "keywords": ["translate", "translation", "language"],
    "created_at": "2026-01-03T20:00:00",
    "dify_app_id": "app-xyz123",
    "is_active": true,
    "metadata": {}
  }
}
```

**Note**: This file is in `.gitignore` to prevent committing agent configurations.

## 🎨 Use Cases

### 1. Domain-Specific Agents

```bash
# Create a medical agent
Agent Name: Medical Advisor Agent
Description: Provides medical information and health advice
Keywords: medical, health, doctor, symptom, diagnosis, treatment
```

### 2. Language-Specific Agents

```bash
# Create a Spanish agent
Agent Name: Spanish Language Agent
Description: Handles all Spanish language tasks
Keywords: spanish, español, translate spanish, spanish grammar
```

### 3. Task-Specific Agents

```bash
# Create a data analysis agent
Agent Name: Data Analysis Agent
Description: Analyzes data and generates insights
Keywords: data, analyze, statistics, chart, graph, insight
```

### 4. Industry-Specific Agents

```bash
# Create a legal agent
Agent Name: Legal Research Agent
Description: Researches legal topics and case law
Keywords: legal, law, case, statute, regulation, contract
```

## 🔄 Integration with Existing System

### Using Both Static and Dynamic Agents

```python
from dynamic_agent_system import DynamicDifyLangGraphSystem

system = DynamicDifyLangGraphSystem()

# Static agents (research, analysis, creative) still work
result1 = system.process_query("Research AI trends")

# Dynamic agents work seamlessly
result2 = system.process_query("Translate this to French")

# Multiple agents can be used together
result3 = system.process_query("Research and translate AI trends to Spanish")
```

### Reloading Agents After Creation

```python
# Create agent via CLI or code
# ...

# Reload agents in running system
system.reload_agents()

# New agent is now available
result = system.process_query("Use my new agent")
```

## 🛠️ Advanced Features

### Custom Metadata

```python
result = manager.create_agent(
    name="Custom Agent",
    description="Agent with custom config",
    keywords=["custom"],
    agent_config={
        "temperature": 0.7,
        "max_tokens": 2000,
        "custom_field": "value"
    }
)
```

### Agent Statistics

```python
stats = manager.get_agent_stats()
print(f"Total agents: {stats['total_agents']}")
print(f"Active agents: {stats['active_agents']}")
print(f"Keyword distribution: {stats['agents_by_keywords']}")
```

### Batch Operations

```python
# Create multiple agents
agents_to_create = [
    ("Agent 1", "Description 1", ["key1", "key2"]),
    ("Agent 2", "Description 2", ["key3", "key4"]),
]

for name, desc, keywords in agents_to_create:
    manager.create_agent(name, desc, keywords)
```

## 🔍 Troubleshooting

### Agent Not Being Selected

**Problem**: Your agent isn't being used for queries.

**Solution**: 
- Check keywords match your query terms
- Use `list_agents()` to verify agent is active
- Add more relevant keywords

### Dify App Creation Fails

**Problem**: Automatic Dify app creation returns an error.

**Solution**:
- Verify `DIFY_API_KEY` is correct
- Check `DIFY_BASE_URL` is accessible
- Use `register_existing_dify_agent()` to manually register

### Agent Not Loading

**Problem**: Agent doesn't appear after creation.

**Solution**:
- Check `agents_registry.json` exists and is valid
- Call `system.reload_agents()` to refresh
- Verify agent `is_active` is `true`

## 📝 Best Practices

### 1. Choose Descriptive Keywords

```python
# Good
keywords = ["translate", "translation", "language", "convert"]

# Bad
keywords = ["do", "thing", "stuff"]
```

### 2. Write Clear Descriptions

```python
# Good
description = "Translates text between English and Spanish, handles idioms"

# Bad
description = "Does translation"
```

### 3. Use Unique Names

```python
# Good
name = "Spanish Translation Agent"

# Bad
name = "Agent 1"
```

### 4. Test After Creation

```python
# Create agent
result = manager.create_agent(...)

# Test immediately
system = DynamicDifyLangGraphSystem()
test_result = system.process_query("Test query with keywords")
```

## 🚦 Migration Guide

### From Static to Dynamic

**Before** (Static agents only):
```python
from agent_system import DifyLangGraphSystem
system = DifyLangGraphSystem()
```

**After** (With dynamic agents):
```python
from dynamic_agent_system import DynamicDifyLangGraphSystem
system = DynamicDifyLangGraphSystem()
```

All existing functionality remains the same!

## 📚 API Reference

### DynamicAgentManager

- `create_agent(name, description, keywords, dify_app_id=None, auto_create_dify=True)`
- `register_existing_dify_agent(dify_app_id, name, description, keywords)`
- `get_agent(agent_id)`
- `list_agents(active_only=True)`
- `update_agent(agent_id, name=None, description=None, keywords=None, is_active=None)`
- `delete_agent(agent_id, soft_delete=True)`
- `get_agent_stats()`

### DynamicDifyLangGraphSystem

- `process_query(query, context=None, verbose=True)`
- `reload_agents()`
- `get_available_agents()`
- `print_agent_info()`
- `get_agent_count()`

## 🎯 Summary

Dynamic agent creation provides:
- ✅ **Minimal effort** - Create agents in seconds
- ✅ **Automatic Dify integration** - No manual configuration
- ✅ **Seamless orchestration** - LangGraph handles routing
- ✅ **Persistent storage** - Agents survive restarts
- ✅ **Full flexibility** - Create unlimited specialized agents

**The architecture remains unchanged**: Dify as Agent Builder, LangGraph as Orchestrator.
