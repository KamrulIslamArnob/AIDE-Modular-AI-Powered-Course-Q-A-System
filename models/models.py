from pydantic import BaseModel, Field
from typing import List
from fastapi import Form
import json

class CreateAgentRequest(BaseModel):
    name: str = Form(...)
    description: str = Form(...)
    examples: List[str] = Form(...)


class QueryRequest(BaseModel):
    query: str
