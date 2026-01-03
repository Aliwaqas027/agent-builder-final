from typing import List
from .base_agent import BaseDifyAgent
from config import config


class DynamicAgent(BaseDifyAgent):
    """
    Dynamic agent that can be created at runtime
    Inherits from BaseDifyAgent to maintain Dify integration
    """
    
    def __init__(
        self,
        agent_id: str,
        agent_name: str,
        description: str,
        keywords: List[str],
        dify_app_id: str = None
    ):
        """
        Initialize a dynamic agent
        
        Args:
            agent_id: Unique identifier for the agent
            agent_name: Display name
            description: Agent description
            keywords: Keywords for agent selection
            dify_app_id: Dify app ID (uses agent_id if not provided)
        """
        # Use dify_app_id if provided, otherwise use agent_id
        dify_id = dify_app_id or agent_id
        
        super().__init__(
            agent_id=dify_id,
            agent_name=agent_name,
            dify_api_key=config.dify_api_key,
            dify_base_url=config.dify_base_url
        )
        
        self.description = description
        self.keywords = keywords
        self.dynamic_agent_id = agent_id
    
    def __repr__(self):
        return f"DynamicAgent(id={self.dynamic_agent_id}, name={self.agent_name})"
