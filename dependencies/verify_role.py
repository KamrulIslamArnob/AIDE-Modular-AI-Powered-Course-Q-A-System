# dependencies/permissions.py

from fastapi import HTTPException, status, Depends
from dependencies.auth_middleware import SupabaseJWTAuth

def is_admin(user: dict = Depends(SupabaseJWTAuth())):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user
