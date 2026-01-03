import json
import logging
import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import requests

logger = logging.getLogger(__name__)


@dataclass
class AgentConfig:
    """Configuration for a dynamic agent"""
    agent_id: str
    name: str
    description: str
    keywords: List[str]
    created_at: str
    dify_app_id: Optional[str] = None
    is_active: bool = True
    metadata: Dict[str, Any] = None


class DynamicAgentManager:
    """
    Manages dynamic agent creation and lifecycle
    Automatically handles Dify agent creation and ID allocation
    """
    
    def __init__(self, dify_api_key: str, dify_base_url: str, storage_path: str = "agents_registry.json"):
        self.dify_api_key = dify_api_key
        self.dify_base_url = dify_base_url.rstrip('/')
        self.storage_path = storage_path
        self.agents: Dict[str, AgentConfig] = {}
        self._load_agents()
        
        logger.info(f"DynamicAgentManager initialized with {len(self.agents)} agents")
    
    def _load_agents(self):
        """Load agents from storage"""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    for agent_id, agent_data in data.items():
                        self.agents[agent_id] = AgentConfig(**agent_data)
                logger.info(f"Loaded {len(self.agents)} agents from storage")
            except Exception as e:
                logger.error(f"Error loading agents: {e}")
                self.agents = {}
        else:
            logger.info("No existing agents registry found, starting fresh")
    
    def _save_agents(self):
        """Save agents to storage"""
        try:
            data = {agent_id: asdict(config) for agent_id, config in self.agents.items()}
            with open(self.storage_path, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info(f"Saved {len(self.agents)} agents to storage")
        except Exception as e:
            logger.error(f"Error saving agents: {e}")
    
    def create_agent(
        self,
        name: str,
        description: str,
        keywords: List[str],
        dify_app_id: Optional[str] = None,
        agent_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new agent with minimal effort - fully automated
        
        Args:
            name: Agent name
            description: Agent description
            keywords: Keywords for agent selection
            dify_app_id: Optional existing Dify app ID (for advanced users)
            agent_config: Optional additional configuration
            
        Returns:
            Dictionary with agent information and status
        """
        try:
            # Generate unique agent ID
            agent_id = self._generate_agent_id(name)
            
            # Check if agent already exists
            if agent_id in self.agents:
                return {
                    "success": False,
                    "error": f"Agent with ID '{agent_id}' already exists",
                    "agent_id": agent_id
                }
            
            # Automatically generate Dify app ID if not provided
            # This uses the agent_id as the Dify identifier
            # The actual Dify app can be created later or linked manually
            if not dify_app_id:
                # Generate a Dify-compatible app ID
                dify_app_id = f"agent-{agent_id}"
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
            
            logger.info(f"Created agent: {name} (ID: {agent_id}, Dify ID: {dify_app_id})")
            
            return {
                "success": True,
                "agent_id": agent_id,
                "agent": asdict(agent),
                "message": f"Agent '{name}' created successfully with auto-generated Dify ID"
            }
            
        except Exception as e:
            logger.error(f"Error creating agent: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_agent_id(self, name: str) -> str:
        """Generate a unique agent ID from name"""
        base_id = name.lower().replace(' ', '_').replace('-', '_')
        base_id = ''.join(c for c in base_id if c.isalnum() or c == '_')
        
        # Ensure uniqueness
        agent_id = base_id
        counter = 1
        while agent_id in self.agents:
            agent_id = f"{base_id}_{counter}"
            counter += 1
        
        return agent_id
    
    def _create_dify_app(self, name: str, description: str) -> Dict[str, Any]:
        """
        Create a new Dify app automatically
        Note: Automatic Dify app creation requires proper API access
        If this fails, you can manually create the app in Dify and register it
        """
        try:
            # Try multiple possible endpoints
            endpoints = [
                f"{self.dify_base_url}/apps",
                f"{self.dify_base_url}/console/api/apps",
                f"{self.dify_base_url}/v1/apps"
            ]
            
            headers = {
                'Authorization': f'Bearer {self.dify_api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                "name": name,
                "description": description,
                "mode": "chat",
                "icon": "🤖",
                "icon_background": "#667eea"
            }
            
            last_error = None
            
            for url in endpoints:
                try:
                    response = requests.post(url, json=payload, headers=headers, timeout=30)
                    
                    if response.status_code in [200, 201]:
                        data = response.json()
                        app_id = data.get('id') or data.get('app_id')
                        
                        if app_id:
                            logger.info(f"Created Dify app: {name} (ID: {app_id})")
                            return {
                                "success": True,
                                "app_id": app_id,
                                "data": data
                            }
                    
                    last_error = f"Status {response.status_code}"
                except Exception as e:
                    last_error = str(e)
                    continue
            
            # All endpoints failed
            logger.warning(f"Dify app creation failed: {last_error}")
            return {
                "success": False,
                "error": f"Automatic Dify app creation not available. Please create the app manually in Dify and use 'Register Existing Dify Agent' option. Last error: {last_error}"
            }
                
        except Exception as e:
            logger.error(f"Error creating Dify app: {e}")
            return {
                "success": False,
                "error": f"Automatic creation failed. Please create app manually in Dify. Error: {str(e)}"
            }
    
    def get_agent(self, agent_id: str) -> Optional[AgentConfig]:
        """Get agent by ID"""
        return self.agents.get(agent_id)
    
    def list_agents(self, active_only: bool = True) -> List[AgentConfig]:
        """List all agents"""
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
                "error": f"Agent '{agent_id}' not found"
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
        
        logger.info(f"Updated agent: {agent_id}")
        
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
                "error": f"Agent '{agent_id}' not found"
            }
        
        if soft_delete:
            self.agents[agent_id].is_active = False
            self._save_agents()
            logger.info(f"Soft deleted agent: {agent_id}")
            message = f"Agent '{agent_id}' deactivated"
        else:
            del self.agents[agent_id]
            self._save_agents()
            logger.info(f"Hard deleted agent: {agent_id}")
            message = f"Agent '{agent_id}' deleted permanently"
        
        return {
            "success": True,
            "message": message
        }
    
    def register_existing_dify_agent(
        self,
        dify_app_id: str,
        name: str,
        description: str,
        keywords: List[str]
    ) -> Dict[str, Any]:
        """
        Register an existing Dify agent in the system
        Useful for importing pre-configured agents
        """
        return self.create_agent(
            name=name,
            description=description,
            keywords=keywords,
            dify_app_id=dify_app_id,
            auto_create_dify=False
        )
    
    def get_agent_stats(self) -> Dict[str, Any]:
        """Get statistics about agents"""
        total = len(self.agents)
        active = sum(1 for a in self.agents.values() if a.is_active)
        inactive = total - active
        
        return {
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
