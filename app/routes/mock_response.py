from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import MockCallBody
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database.db_model_v2 import Project, Module, ProjectUser
from app.services.llm_service import LLMService
from app.database.db import get_db


router = APIRouter()

_default_messages = {
    400: "Bad Request",
    401: "Unauthorized", 
    403: "Forbidden", 
    404: "Not Found",
    409: "Conflict", 
    422: "Unprocessable Entity", 
    500: "Internal Server Error",
    502: "Bad Gateway", 
    503: "Service Unavailable"
}

@router.post("/mockserver/mock/{project_name}/{module_name}")
async def generate_mock_response(project_name: str, module_name: str, body: MockCallBody, db: AsyncSession = Depends(get_db)):
    endpoint_id = f"{project_name}/{module_name}"

    status_code = body.status_code or 200
    if status_code != 200:
        detail = _default_messages.get(status_code, "Custom error")
        raise HTTPException(status_code, detail)

    result = await db.execute(
        select(Project).where(Project.project_name == project_name)
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(404, f"Project '{project_name}' not found. Please register it first.")

    # Step 2: Get module by project ID
    result = await db.execute(
        select(Module).where(Module.module_name == module_name, Module.project_id == project.project_id)
    )
    module = result.scalar_one_or_none()

    if not module:
        raise HTTPException(404, f"Module '{module_name}' not found in project '{project_name}'.")

    #prepare combined payload for LLM
    payload = {
        "schema": module.schema,
        "input": body.input or {}
    }    

    try:
        llm = LLMService(mode="mock")
        return llm.generate(payload)
    except Exception as e:
        raise HTTPException(500, f"Mock generation error: {str(e)}")