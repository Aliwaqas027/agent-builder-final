"""
Multi-Tenant Agent Manager with Complete Data Isolation
Each tenant has separate agent registry and configuration
"""
import json
import logging
import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

from dynamic_agent_manager import AgentConfig

logger = logging.getLogger(__name__)


class MultiTenantAgentManager:
    """
    Agent manager with multi-tenant support
    Ensures complete data isolation between tenants
    """
    
    def __init__(self, tenant_id: str, storage_path: str, dify_api_key: str, dify_base_url: str):
        """
        Initialize agent manager for a specific tenant
        
        Args:
            tenant_id: Unique tenant identifier
            storage_path: Path to tenant's storage directory
            dify_api_key: Dify API key
            dify_base_url: Dify base URL
        """
        self.tenant_id = tenant_id
        self.storage_path = storage_path
        self.dify_api_key = dify_api_key
        self.dify_base_url = dify_base_url.rstrip('/')
        self.agents: Dict[str, AgentConfig] = {}
        
        # Ensure tenant directory exists
        os.makedirs(storage_path, exist_ok=True)
        
        # Load tenant-specific agents
        self._load_agents()
        
        logger.info(f"MultiTenantAgentManager initialized for tenant '{tenant_id}' with {len(self.agents)} agents")
    
    def _get_registry_path(self) -> str:
        """Get path to tenant's agent registry"""
        return os.path.join(self.storage_path, "agents_registry.json")
    
    def _load_agents(self):
        """Load agents from tenant-specific storage"""
        registry_path = self._get_registry_path()
        
        if os.path.exists(registry_path):
            try:
                with open(registry_path, 'r') as f:
                    data = json.load(f)
                    for agent_id, agent_data in data.items():
                        self.agents[agent_id] = AgentConfig(**agent_data)
                logger.info(f"Loaded {len(self.agents)} agents for tenant '{self.tenant_id}'")
            except Exception as e:
                logger.error(f"Error loading agents for tenant '{self.tenant_id}': {e}")
                self.agents = {}
        else:
            logger.info(f"No existing agents for tenant '{self.tenant_id}', starting fresh")
    
    def _save_agents(self):
        """Save agents to tenant-specific storage"""
        try:
            registry_path = self._get_registry_path()
            data = {agent_id: asdict(config) for agent_id, config in self.agents.items()}
            
            with open(registry_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Saved {len(self.agents)} agents for tenant '{self.tenant_id}'")
        except Exception as e:
            logger.error(f"Error saving agents for tenant '{self.tenant_id}': {e}")
    
    def create_agent(
        self,
        name: str,
        description: str,
        keywords: List[str],
        dify_app_id: Optional[str] = None,
        agent_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new agent for this tenant
        
        Args:
            name: Agent name
            description: Agent description
            keywords: Keywords for agent selection
            dify_app_id: Optional existing Dify app ID
            agent_config: Optional additional configuration
            
        Returns:
            Dictionary with agent information and status
        """
        try:
            # Generate unique agent ID (scoped to tenant)
            agent_id = self._generate_agent_id(name)
            
            # Check if agent already exists for this tenant
            if agent_id in self.agents:
                return {
                    "success": False,
                    "error": f"Agent with ID '{agent_id}' already exists for this tenant",
                    "agent_id": agent_id
                }
            
            # Automatically generate Dify app ID if not provided
            if not dify_app_id:
                dify_app_id = f"tenant-{self.tenant_id}-agent-{agent_id}"
                logger.info(f"Auto-generated Dify app ID: {dify_app_id}")
            
            # Create agent configuration
            agent = AgentConfig(
                agent_id=agent_id,
                name=name,
                description=description,
                keywords=keywords,
                created_at=datetime.now().isoformat(),
                dify_app_id=dify_app_id,
                is_active=True,
                metadata=agent_config or {}
            )
            
            # Store agent
            self.agents[agent_id] = agent
            self._save_agents()
            
            logger.info(f"Created agent for tenant '{self.tenant_id}': {name} (ID: {agent_id})")
            
            return {
                "success": True,
                "agent_id": agent_id,
                "agent": asdict(agent),
                "message": f"Agent '{name}' created successfully for tenant '{self.tenant_id}'"
            }
            
        except Exception as e:
            logger.error(f"Error creating agent for tenant '{self.tenant_id}': {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_agent_id(self, name: str) -> str:
        """Generate unique agent ID from name"""
        base_id = name.lower().replace(' ', '_').replace('-', '_')
        base_id = ''.join(c for c in base_id if c.isalnum() or c == '_')
        
        # Ensure uniqueness within tenant
        agent_id = base_id
        counter = 1
        while agent_id in self.agents:
            agent_id = f"{base_id}_{counter}"
            counter += 1
        
        return agent_id
    
    def get_agent(self, agent_id: str) -> Optional[AgentConfig]:
        """Get agent by ID (tenant-scoped)"""
        return self.agents.get(agent_id)
    
    def list_agents(self, active_only: bool = True) -> List[AgentConfig]:
        """List all agents for this tenant"""
        agents = list(self.agents.values())
        if active_only:
            agents = [a for a in agents if a.is_active]
        return agents
    
    def update_agent(
        self,
        agent_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        keywords: Optional[List[str]] = None,
        is_active: Optional[bool] = None
    ) -> Dict[str, Any]:
        """Update an existing agent"""
        if agent_id not in self.agents:
            return {
                "success": False,
                "error": f"Agent '{agent_id}' not found for this tenant"
            }
        
        agent = self.agents[agent_id]
        
        if name is not None:
            agent.name = name
        if description is not None:
            agent.description = description
        if keywords is not None:
            agent.keywords = keywords
        if is_active is not None:
            agent.is_active = is_active
        
        self._save_agents()
        
        logger.info(f"Updated agent for tenant '{self.tenant_id}': {agent_id}")
        
        return {
            "success": True,
            "agent": asdict(agent),
            "message": f"Agent '{agent_id}' updated successfully"
        }
    
    def delete_agent(self, agent_id: str, soft_delete: bool = True) -> Dict[str, Any]:
        """Delete an agent (soft delete by default)"""
        if agent_id not in self.agents:
            return {
                "success": False,
                "error": f"Agent '{agent_id}' not found for this tenant"
            }
        
        if soft_delete:
            self.agents[agent_id].is_active = False
            self._save_agents()
            logger.info(f"Soft deleted agent for tenant '{self.tenant_id}': {agent_id}")
            message = f"Agent '{agent_id}' deactivated"
        else:
            del self.agents[agent_id]
            self._save_agents()
            logger.info(f"Hard deleted agent for tenant '{self.tenant_id}': {agent_id}")
            message = f"Agent '{agent_id}' deleted permanently"
        
        return {
            "success": True,
            "message": message
        }
    
    def get_agent_stats(self) -> Dict[str, Any]:
        """Get statistics about agents for this tenant"""
        total = len(self.agents)
        active = sum(1 for a in self.agents.values() if a.is_active)
        inactive = total - active
        
        return {
            "tenant_id": self.tenant_id,
            "total_agents": total,
            "active_agents": active,
            "inactive_agents": inactive,
            "agents_by_keywords": self._get_keyword_distribution()
        }
    
    def _get_keyword_distribution(self) -> Dict[str, int]:
        """Get distribution of keywords across agents"""
        keyword_count = {}
        for agent in self.agents.values():
            if agent.is_active:
                for keyword in agent.keywords:
                    keyword_count[keyword] = keyword_count.get(keyword, 0) + 1
        return keyword_count
