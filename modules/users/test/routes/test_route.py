from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from fastapi import status, HTTPException
from dependencies.auth_middleware import SupabaseJWTAuth
from dependencies.verify_role import is_admin

router = APIRouter()

@router.get("/test")
def test_route(user: dict = Depends(SupabaseJWTAuth())):
    """Test route to check if the user is authenticated."""
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status": "success",
            "message": "User is authenticated",
            "data": user
        }
    )
    
    
@router.get("/test-admin")
def test_admin_route(user: dict = Depends(is_admin)):
    """Test route to check if the user is an admin."""
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status": "success",
            "message": "User is an admin",
            "data": user
        }
    )