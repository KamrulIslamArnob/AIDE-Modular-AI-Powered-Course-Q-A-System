from fastapi import APIRouter
from modules.agent.services.query_service import query_service

router = APIRouter()

@router.post("/query")
async def query_endpoint(query: str):
    return await query_service(query) 