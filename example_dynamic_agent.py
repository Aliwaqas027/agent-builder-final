#!/usr/bin/env python3
"""
Example: Creating and using dynamic agents
Demonstrates minimal effort agent creation with automatic Dify integration
"""
from dynamic_agent_manager import DynamicAgentManager
from dynamic_agent_system import DynamicDifyLangGraphSystem
from config import config


def example_create_agent():
    """Example: Create a new agent programmatically"""
    print("\n" + "="*70)
    print("Example 1: Creating a Translation Agent")
    print("="*70 + "\n")
    
    # Initialize manager
    manager = DynamicAgentManager(
        dify_api_key=config.dify_api_key,
        dify_base_url=config.dify_base_url
    )
    
    # Create agent with minimal effort
    result = manager.create_agent(
        name="Translation Agent",
        description="Translates text between different languages",
        keywords=["translate", "translation", "language", "convert"],
        auto_create_dify=True  # Automatically creates Dify app
    )
    
    if result["success"]:
        print(f"✅ Agent created successfully!")
        print(f"   Agent ID: {result['agent_id']}")
        print(f"   Dify App ID: {result['agent'].get('dify_app_id')}")
    else:
        print(f"❌ Failed: {result.get('error')}")


def example_use_dynamic_agent():
    """Example: Use dynamic agents in queries"""
    print("\n" + "="*70)
    print("Example 2: Using Dynamic Agents")
    print("="*70 + "\n")
    
    # Initialize system (automatically loads all agents)
    system = DynamicDifyLangGraphSystem()
    
    # Show available agents
    print("Available agents:")
    agents = system.get_available_agents()
    for agent_id, info in agents.items():
        status = "✅" if info['available'] else "❌"
        print(f"  {status} {info['name']}")
    
    print("\n" + "-"*70 + "\n")
    
    # Use dynamic agent
    query = "Translate 'Hello, how are you?' to Spanish"
    print(f"Query: {query}\n")
    
    result = system.process_query(query, verbose=False)
    
    if result['success']:
        print(f"🤖 Agents Used: {result['agents_used_display']}")
        print(f"\nResponse:\n{result['response']}")
    else:
        print(f"❌ Error: {result.get('error')}")


def example_list_agents():
    """Example: List all agents"""
    print("\n" + "="*70)
    print("Example 3: Listing All Agents")
    print("="*70 + "\n")
    
    manager = DynamicAgentManager(
        dify_api_key=config.dify_api_key,
        dify_base_url=config.dify_base_url
    )
    
    agents = manager.list_agents(active_only=True)
    
    print(f"Total active agents: {len(agents)}\n")
    
    for agent in agents:
        print(f"📋 {agent.name}")
        print(f"   ID: {agent.agent_id}")
        print(f"   Description: {agent.description}")
        print(f"   Keywords: {', '.join(agent.keywords)}")
        print(f"   Created: {agent.created_at}")
        print()


def example_agent_stats():
    """Example: View agent statistics"""
    print("\n" + "="*70)
    print("Example 4: Agent Statistics")
    print("="*70 + "\n")
    
    manager = DynamicAgentManager(
        dify_api_key=config.dify_api_key,
        dify_base_url=config.dify_base_url
    )
    
    stats = manager.get_agent_stats()
    
    print(f"Total Agents: {stats['total_agents']}")
    print(f"Active Agents: {stats['active_agents']}")
    print(f"Inactive Agents: {stats['inactive_agents']}")
    
    if stats['agents_by_keywords']:
        print("\nTop Keywords:")
        sorted_keywords = sorted(
            stats['agents_by_keywords'].items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        for keyword, count in sorted_keywords:
            print(f"  {keyword}: {count} agent(s)")


def example_multiple_agents():
    """Example: Create multiple specialized agents"""
    print("\n" + "="*70)
    print("Example 5: Creating Multiple Specialized Agents")
    print("="*70 + "\n")
    
    manager = DynamicAgentManager(
        dify_api_key=config.dify_api_key,
        dify_base_url=config.dify_base_url
    )
    
    # Define multiple agents
    agents_to_create = [
        {
            "name": "Code Review Agent",
            "description": "Reviews code for bugs, style, and best practices",
            "keywords": ["code", "review", "bug", "style", "refactor", "quality"]
        },
        {
            "name": "Summarization Agent",
            "description": "Summarizes long texts into concise summaries",
            "keywords": ["summarize", "summary", "tldr", "brief", "condense"]
        },
        {
            "name": "Email Writer Agent",
            "description": "Writes professional emails and messages",
            "keywords": ["email", "write", "message", "letter", "correspondence"]
        }
    ]
    
    # Create agents
    for agent_config in agents_to_create:
        print(f"Creating: {agent_config['name']}...")
        result = manager.create_agent(
            name=agent_config['name'],
            description=agent_config['description'],
            keywords=agent_config['keywords'],
            auto_create_dify=True
        )
        
        if result["success"]:
            print(f"  ✅ Created with ID: {result['agent_id']}")
        else:
            print(f"  ❌ Failed: {result.get('error')}")
        print()


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("Dynamic Agent Creation Examples")
    print("Dify as Agent Builder | LangGraph as Orchestrator")
    print("="*70)
    
    try:
        # Example 1: Create a single agent
        example_create_agent()
        
        # Example 2: Use dynamic agents
        example_use_dynamic_agent()
        
        # Example 3: List all agents
        example_list_agents()
        
        # Example 4: View statistics
        example_agent_stats()
        
        # Example 5: Create multiple agents
        # Uncomment to run:
        # example_multiple_agents()
        
        print("\n" + "="*70)
        print("Examples completed!")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}\n")


if __name__ == "__main__":
    main()
