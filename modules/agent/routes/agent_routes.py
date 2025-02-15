from fastapi import APIRouter, Form, File, UploadFile
from typing import List
from modules.agent.services.agent_service import create_agent_service

router = APIRouter()

@router.post("/admin/create_agent")
async def create_agent(
    name: str = Form(...),
    description: str = Form(...),
    examples: List[str] = Form(...),
    files: List[UploadFile] = File(...),
):
    return await create_agent_service(name, description, examples, files) 