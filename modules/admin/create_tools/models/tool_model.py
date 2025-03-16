from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ToolModel(BaseModel):
    """Tool model for creating a new tool."""
    id: Optional[str] = None
    name: str
    description: str
    code: str
    created_by: str
    created_at: Optional[datetime] = None
