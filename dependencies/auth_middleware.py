# dependencies/auth.py

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from configs.supabase.supabase_config import supabase


class SupabaseJWTAuth:
    def __init__(self):
        self.security = HTTPBearer()

    async def __call__(
        self, credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())
    ):
        token = credentials.credentials

        try:
            user = supabase.auth.get_user(token)
            if not user:
                raise HTTPException(status_code=401, detail="Invalid token")

            user_id = user.user.id

            response = (
                supabase.table("profiles").select("*").eq("id", user_id).execute()
            )
            if len(response.data) == 0:
                raise HTTPException(status_code=404, detail="User profile not found")

            # Return user profile as dict
            return response.data[0]

        except Exception as e:
            raise HTTPException(status_code=401, detail=str(e))
