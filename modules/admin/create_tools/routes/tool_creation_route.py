from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from modules.admin.create_tools.services.create_tool_service import (
    create_tool_service,
)
from modules.admin.create_tools.models.tool_model import ToolModel
from dependencies.verify_role import is_admin

router = APIRouter()

@router.post("/create_tool")
def create_tool(
    tool_data: ToolModel,
    user=Depends(is_admin)  # Ensures only admins can access this
):
    """
    Route to create a new tool. Only accessible by admin users.
    """
    try:
        created_tool = create_tool_service(tool_data)
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "status": "success",
                "message": "Tool created successfully",
                "tool": created_tool,
            },
        )
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={
                "status": "error",
                "message": e.detail,
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status": "error",
                "message": f"An error occurred: {str(e)}",
            },
        )
