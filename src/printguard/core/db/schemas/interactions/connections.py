import uuid
from typing import Optional, Any
from pydantic import BaseModel, ConfigDict, field_validator
from ....connections import ConnectionConfig, ConnectionConfigRoot

class ConnectionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    configuration: ConnectionConfig
    
    @field_validator("configuration", mode="before")
    @classmethod
    def extract_root_config(cls, v: Any) -> Any:
        """Extract the inner config from ConnectionConfigRoot wrapper."""
        if hasattr(v, 'root'):
            return v.root
        return v

class ConnectionCreate(BaseModel):
    name: str
    configuration: ConnectionConfig

class ConnectionUpdate(BaseModel):
    name: Optional[str] = None
    configuration: Optional[ConnectionConfig] = None