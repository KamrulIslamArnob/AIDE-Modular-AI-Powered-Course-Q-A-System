import uuid
from datetime import datetime, timezone
from modules.admin.create_tools.models.tool_model import ToolModel
from configs.supabase.supabase_config import supabase
from fastapi import HTTPException

def create_tool_service(tool_data: ToolModel):
    """
    Service to create a new tool with error handling.
    """
    try:
        tool_payload = tool_data.model_dump()
        tool_payload["id"] = str(uuid.uuid4())
        tool_payload["created_at"] = datetime.now(timezone.utc).isoformat()

        result = supabase.table("tools").insert(tool_payload).execute()

        if result.data:
            return result.data[0]
        else:
            raise HTTPException(status_code=500, detail="Tool creation failed. No data returned from Supabase.")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tool creation error: {str(e)}")
