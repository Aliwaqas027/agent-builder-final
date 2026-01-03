"""
Multi-Tenant Manager for Workspace/Realm Isolation
Handles tenant creation, management, and data isolation
"""
import json
import os
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import hashlib

logger = logging.getLogger(__name__)


@dataclass
class TenantConfig:
    """Configuration for a tenant/workspace"""
    tenant_id: str
    name: str
    description: str
    created_at: str
    is_active: bool = True
    metadata: Dict[str, Any] = None
    api_keys: List[str] = None
    max_agents: int = 100
    max_queries_per_day: int = 10000


class TenantManager:
    """
    Manages multi-tenant workspaces with complete data isolation
    Each tenant has separate agent registry, conversation history, and settings
    """
    
    def __init__(self, storage_path: str = "tenants"):
        self.storage_path = storage_path
        self.tenants: Dict[str, TenantConfig] = {}
        self._ensure_storage_directory()
        self._load_tenants()
        
        logger.info(f"TenantManager initialized with {len(self.tenants)} tenants")
    
    def _ensure_storage_directory(self):
        """Ensure tenant storage directory exists"""
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path)
            logger.info(f"Created tenant storage directory: {self.storage_path}")
    
    def _get_tenant_file_path(self) -> str:
        """Get path to tenants configuration file"""
        return os.path.join(self.storage_path, "tenants.json")
    
    def _load_tenants(self):
        """Load all tenants from storage"""
        tenant_file = self._get_tenant_file_path()
        
        if os.path.exists(tenant_file):
            try:
                with open(tenant_file, 'r') as f:
                    data = json.load(f)
                    for tenant_id, tenant_data in data.items():
                        self.tenants[tenant_id] = TenantConfig(**tenant_data)
                logger.info(f"Loaded {len(self.tenants)} tenants from storage")
            except Exception as e:
                logger.error(f"Error loading tenants: {e}")
                self.tenants = {}
        else:
            logger.info("No existing tenants found, starting fresh")
    
    def _save_tenants(self):
        """Save all tenants to storage"""
        try:
            tenant_file = self._get_tenant_file_path()
            data = {tenant_id: asdict(config) for tenant_id, config in self.tenants.items()}
            
            with open(tenant_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Saved {len(self.tenants)} tenants to storage")
        except Exception as e:
            logger.error(f"Error saving tenants: {e}")
    
    def create_tenant(
        self,
        name: str,
        description: str,
        max_agents: int = 100,
        max_queries_per_day: int = 10000,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new tenant/workspace with isolated data
        
        Args:
            name: Tenant name
            description: Tenant description
            max_agents: Maximum number of agents allowed
            max_queries_per_day: Maximum queries per day
            metadata: Additional metadata
            
        Returns:
            Dictionary with tenant information
        """
        try:
            # Generate unique tenant ID
            tenant_id = self._generate_tenant_id(name)
            
            # Check if tenant already exists
            if tenant_id in self.tenants:
                return {
                    "success": False,
                    "error": f"Tenant with ID '{tenant_id}' already exists",
                    "tenant_id": tenant_id
                }
            
            # Generate API key for tenant
            api_key = self._generate_api_key(tenant_id)
            
            # Create tenant configuration
            tenant = TenantConfig(
                tenant_id=tenant_id,
                name=name,
                description=description,
                created_at=datetime.now().isoformat(),
                is_active=True,
                metadata=metadata or {},
                api_keys=[api_key],
                max_agents=max_agents,
                max_queries_per_day=max_queries_per_day
            )
            
            # Create tenant-specific directories
            self._create_tenant_directories(tenant_id)
            
            # Store tenant
            self.tenants[tenant_id] = tenant
            self._save_tenants()
            
            logger.info(f"Created tenant: {name} (ID: {tenant_id})")
            
            return {
                "success": True,
                "tenant_id": tenant_id,
                "api_key": api_key,
                "tenant": asdict(tenant),
                "message": f"Tenant '{name}' created successfully"
            }
            
        except Exception as e:
            logger.error(f"Error creating tenant: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_tenant_id(self, name: str) -> str:
        """Generate unique tenant ID from name"""
        base_id = name.lower().replace(' ', '_').replace('-', '_')
        base_id = ''.join(c for c in base_id if c.isalnum() or c == '_')
        
        # Ensure uniqueness
        tenant_id = base_id
        counter = 1
        while tenant_id in self.tenants:
            tenant_id = f"{base_id}_{counter}"
            counter += 1
        
        return tenant_id
    
    def _generate_api_key(self, tenant_id: str) -> str:
        """Generate API key for tenant"""
        timestamp = datetime.now().isoformat()
        data = f"{tenant_id}:{timestamp}".encode()
        hash_obj = hashlib.sha256(data)
        return f"tenant_{hash_obj.hexdigest()[:32]}"
    
    def _create_tenant_directories(self, tenant_id: str):
        """Create tenant-specific directories for data isolation"""
        tenant_dir = self.get_tenant_directory(tenant_id)
        
        directories = [
            tenant_dir,
            os.path.join(tenant_dir, "agents"),
            os.path.join(tenant_dir, "conversations"),
            os.path.join(tenant_dir, "logs")
        ]
        
        for directory in directories:
            if not os.path.exists(directory):
                os.makedirs(directory)
        
        logger.info(f"Created directories for tenant: {tenant_id}")
    
    def get_tenant_directory(self, tenant_id: str) -> str:
        """Get the base directory for a tenant"""
        return os.path.join(self.storage_path, tenant_id)
    
    def get_tenant_agents_registry_path(self, tenant_id: str) -> str:
        """Get path to tenant's agents registry"""
        return os.path.join(self.get_tenant_directory(tenant_id), "agents", "agents_registry.json")
    
    def get_tenant(self, tenant_id: str) -> Optional[TenantConfig]:
        """Get tenant by ID"""
        return self.tenants.get(tenant_id)
    
    def get_tenant_by_api_key(self, api_key: str) -> Optional[TenantConfig]:
        """Get tenant by API key"""
        for tenant in self.tenants.values():
            if api_key in (tenant.api_keys or []):
                return tenant
        return None
    
    def list_tenants(self, active_only: bool = True) -> List[TenantConfig]:
        """List all tenants"""
        tenants = list(self.tenants.values())
        if active_only:
            tenants = [t for t in tenants if t.is_active]
        return tenants
    
    def update_tenant(
        self,
        tenant_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        is_active: Optional[bool] = None,
        max_agents: Optional[int] = None,
        max_queries_per_day: Optional[int] = None
    ) -> Dict[str, Any]:
        """Update tenant configuration"""
        if tenant_id not in self.tenants:
            return {
                "success": False,
                "error": f"Tenant '{tenant_id}' not found"
            }
        
        tenant = self.tenants[tenant_id]
        
        if name is not None:
            tenant.name = name
        if description is not None:
            tenant.description = description
        if is_active is not None:
            tenant.is_active = is_active
        if max_agents is not None:
            tenant.max_agents = max_agents
        if max_queries_per_day is not None:
            tenant.max_queries_per_day = max_queries_per_day
        
        self._save_tenants()
        
        logger.info(f"Updated tenant: {tenant_id}")
        
        return {
            "success": True,
            "tenant": asdict(tenant),
            "message": f"Tenant '{tenant_id}' updated successfully"
        }
    
    def delete_tenant(self, tenant_id: str, hard_delete: bool = False) -> Dict[str, Any]:
        """Delete tenant (soft delete by default)"""
        if tenant_id not in self.tenants:
            return {
                "success": False,
                "error": f"Tenant '{tenant_id}' not found"
            }
        
        if hard_delete:
            # Remove tenant data directory
            import shutil
            tenant_dir = self.get_tenant_directory(tenant_id)
            if os.path.exists(tenant_dir):
                shutil.rmtree(tenant_dir)
            
            # Remove from tenants
            del self.tenants[tenant_id]
            self._save_tenants()
            
            logger.info(f"Hard deleted tenant: {tenant_id}")
            message = f"Tenant '{tenant_id}' deleted permanently"
        else:
            # Soft delete - just deactivate
            self.tenants[tenant_id].is_active = False
            self._save_tenants()
            
            logger.info(f"Soft deleted tenant: {tenant_id}")
            message = f"Tenant '{tenant_id}' deactivated"
        
        return {
            "success": True,
            "message": message
        }
    
    def generate_new_api_key(self, tenant_id: str) -> Dict[str, Any]:
        """Generate new API key for tenant"""
        if tenant_id not in self.tenants:
            return {
                "success": False,
                "error": f"Tenant '{tenant_id}' not found"
            }
        
        tenant = self.tenants[tenant_id]
        new_api_key = self._generate_api_key(tenant_id)
        
        if tenant.api_keys is None:
            tenant.api_keys = []
        
        tenant.api_keys.append(new_api_key)
        self._save_tenants()
        
        logger.info(f"Generated new API key for tenant: {tenant_id}")
        
        return {
            "success": True,
            "api_key": new_api_key,
            "message": "New API key generated successfully"
        }
    
    def revoke_api_key(self, tenant_id: str, api_key: str) -> Dict[str, Any]:
        """Revoke an API key"""
        if tenant_id not in self.tenants:
            return {
                "success": False,
                "error": f"Tenant '{tenant_id}' not found"
            }
        
        tenant = self.tenants[tenant_id]
        
        if tenant.api_keys and api_key in tenant.api_keys:
            tenant.api_keys.remove(api_key)
            self._save_tenants()
            
            logger.info(f"Revoked API key for tenant: {tenant_id}")
            
            return {
                "success": True,
                "message": "API key revoked successfully"
            }
        else:
            return {
                "success": False,
                "error": "API key not found"
            }
    
    def get_tenant_stats(self) -> Dict[str, Any]:
        """Get statistics about tenants"""
        total = len(self.tenants)
        active = sum(1 for t in self.tenants.values() if t.is_active)
        inactive = total - active
        
        return {
            "total_tenants": total,
            "active_tenants": active,
            "inactive_tenants": inactive
        }
