#!/usr/bin/env python3
"""
Interactive CLI for creating and managing dynamic agents
Minimal effort agent creation with automatic Dify ID allocation
"""
import sys
from typing import List
from dynamic_agent_manager import DynamicAgentManager
from config import config


def print_header(text: str):
    """Print a formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def print_success(text: str):
    """Print success message"""
    print(f"✅ {text}")


def print_error(text: str):
    """Print error message"""
    print(f"❌ {text}")


def print_info(text: str):
    """Print info message"""
    print(f"ℹ️  {text}")


def get_input(prompt: str, default: str = None) -> str:
    """Get user input with optional default"""
    if default:
        user_input = input(f"{prompt} [{default}]: ").strip()
        return user_input if user_input else default
    return input(f"{prompt}: ").strip()


def get_keywords() -> List[str]:
    """Get keywords from user"""
    print("\nEnter keywords that describe when this agent should be used.")
    print("Examples: 'research', 'analyze', 'create', 'summarize', 'translate'")
    print("Enter keywords separated by commas:")
    
    keywords_input = input("Keywords: ").strip()
    keywords = [k.strip().lower() for k in keywords_input.split(',') if k.strip()]
    
    if not keywords:
        print_error("At least one keyword is required")
        return get_keywords()
    
    return keywords


def create_agent_interactive(manager: DynamicAgentManager):
    """Interactive agent creation"""
    print_header("Create New Agent")
    
    print("Create a custom agent with just 3 inputs!")
    print("Dify ID is automatically allocated - no manual configuration needed.\n")
    
    # Get agent details
    name = get_input("Agent Name (e.g., 'Translation Agent', 'Code Review Agent')")
    if not name:
        print_error("Agent name is required")
        return
    
    description = get_input("Agent Description (what does it do?)")
    if not description:
        print_error("Description is required")
        return
    
    keywords = get_keywords()
    
    # Confirm creation
    print("\n" + "-"*70)
    print("Agent Summary:")
    print(f"  Name: {name}")
    print(f"  Description: {description}")
    print(f"  Keywords: {', '.join(keywords)}")
    print(f"  Dify ID: Will be auto-generated")
    print("-"*70)
    
    confirm = get_input("\nCreate this agent? (yes/no)", "yes").lower()
    
    if confirm not in ['yes', 'y']:
        print_info("Agent creation cancelled")
        return
    
    # Create agent
    print("\n🔄 Creating agent with auto-generated Dify ID...")
    result = manager.create_agent(
        name=name,
        description=description,
        keywords=keywords
    )
    
    if result["success"]:
        print_success(result["message"])
        print(f"\n📋 Agent ID: {result['agent_id']}")
        print(f"🔗 Auto-generated Dify ID: {result['agent']['dify_app_id']}")
        print("\n✨ Your agent is ready to use! It will be automatically loaded by the system.")
    else:
        print_error(f"Failed to create agent: {result.get('error')}")


def register_existing_agent(manager: DynamicAgentManager):
    """Register an existing Dify agent"""
    print_header("Register Existing Dify Agent")
    
    print("Register an agent you've already created in Dify.\n")
    
    dify_app_id = get_input("Dify App ID")
    if not dify_app_id:
        print_error("Dify App ID is required")
        return
    
    name = get_input("Agent Name")
    if not name:
        print_error("Agent name is required")
        return
    
    description = get_input("Agent Description")
    if not description:
        print_error("Description is required")
        return
    
    keywords = get_keywords()
    
    # Register agent
    print("\n🔄 Registering agent...")
    result = manager.register_existing_dify_agent(
        dify_app_id=dify_app_id,
        name=name,
        description=description,
        keywords=keywords
    )
    
    if result["success"]:
        print_success(result["message"])
        print(f"\n📋 Agent ID: {result['agent_id']}")
    else:
        print_error(f"Failed to register agent: {result.get('error')}")


def list_agents(manager: DynamicAgentManager):
    """List all agents"""
    print_header("All Agents")
    
    agents = manager.list_agents(active_only=False)
    
    if not agents:
        print_info("No agents found. Create your first agent!")
        return
    
    for i, agent in enumerate(agents, 1):
        status = "✅ Active" if agent.is_active else "❌ Inactive"
        print(f"\n{i}. {agent.name} ({status})")
        print(f"   ID: {agent.agent_id}")
        print(f"   Description: {agent.description}")
        print(f"   Keywords: {', '.join(agent.keywords)}")
        if agent.dify_app_id:
            print(f"   Dify App ID: {agent.dify_app_id}")
        print(f"   Created: {agent.created_at}")
    
    print(f"\n{'='*70}")
    print(f"Total: {len(agents)} agents")


def view_stats(manager: DynamicAgentManager):
    """View agent statistics"""
    print_header("Agent Statistics")
    
    stats = manager.get_agent_stats()
    
    print(f"Total Agents: {stats['total_agents']}")
    print(f"Active Agents: {stats['active_agents']}")
    print(f"Inactive Agents: {stats['inactive_agents']}")
    
    if stats['agents_by_keywords']:
        print("\nKeyword Distribution:")
        for keyword, count in sorted(stats['agents_by_keywords'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {keyword}: {count} agent(s)")


def delete_agent(manager: DynamicAgentManager):
    """Delete an agent"""
    print_header("Delete Agent")
    
    agent_id = get_input("Agent ID to delete")
    if not agent_id:
        print_error("Agent ID is required")
        return
    
    agent = manager.get_agent(agent_id)
    if not agent:
        print_error(f"Agent '{agent_id}' not found")
        return
    
    print(f"\nAgent: {agent.name}")
    print(f"Description: {agent.description}")
    
    confirm = get_input("\nAre you sure you want to delete this agent? (yes/no)", "no").lower()
    
    if confirm not in ['yes', 'y']:
        print_info("Deletion cancelled")
        return
    
    soft = get_input("Soft delete (deactivate) or hard delete (permanent)? (soft/hard)", "soft").lower()
    
    result = manager.delete_agent(agent_id, soft_delete=(soft == "soft"))
    
    if result["success"]:
        print_success(result["message"])
    else:
        print_error(f"Failed to delete agent: {result.get('error')}")


def main_menu():
    """Display main menu and handle user choice"""
    print_header("Dynamic Agent Creator")
    print("Dify as Agent Builder | LangGraph as Orchestrator\n")
    
    print("1. Create New Agent (Auto Dify)")
    print("2. Register Existing Dify Agent")
    print("3. List All Agents")
    print("4. View Statistics")
    print("5. Delete Agent")
    print("6. Exit")
    
    choice = get_input("\nSelect option (1-6)", "1")
    return choice


def main():
    """Main application"""
    try:
        # Initialize manager
        manager = DynamicAgentManager(
            dify_api_key=config.dify_api_key,
            dify_base_url=config.dify_base_url
        )
        
        while True:
            choice = main_menu()
            
            if choice == "1":
                create_agent_interactive(manager)
            elif choice == "2":
                register_existing_agent(manager)
            elif choice == "3":
                list_agents(manager)
            elif choice == "4":
                view_stats(manager)
            elif choice == "5":
                delete_agent(manager)
            elif choice == "6":
                print("\n👋 Goodbye!\n")
                break
            else:
                print_error("Invalid option. Please select 1-6.")
            
            input("\nPress Enter to continue...")
    
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!\n")
        sys.exit(0)
    except Exception as e:
        print_error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
