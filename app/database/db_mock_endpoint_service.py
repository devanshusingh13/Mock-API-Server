from sqlalchemy.future import select
from fastapi import HTTPException
from uuid import uuid4, UUID
from app.database.db_model_v2 import Project, Module, ProjectUser, ModuleUser, UserRole 
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

async def save_mock_endpoint(
    session: AsyncSession, 
    project_name: str, 
    module_name: str, 
    schema: dict, 
    user_id: Optional[UUID] = None, 
    role: Optional[UserRole] = None
    ):   

    # Get or create project
    result = await session.execute(
        select(Project).where(Project.project_name == project_name)
    )
    project = result.scalar_one_or_none()

    if not project:
        project = Project(
            project_id=uuid4(),
            project_name=project_name
        )
        session.add(project)
        await session.flush()

        if user_id and role:
            session.add(ProjectUser(
                project_id = project.project_id,
                user_id = user_id,
                role = role
            ))
    # Check if module already exists
    result = await session.execute(
        select(Module).where(Module.module_name == module_name, Module.project_id == project.project_id)
    )
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail=f"Endpoint {project_name}/{module_name} already exists.")
    # Save new module
    new_module = Module(
        module_id=uuid4(),
        module_name=module_name,
        project_id=project.project_id,
        schema=schema,
        created_at=datetime.utcnow()
    )
    try:
        session.add(new_module)
        await session.flush()
        if user_id and role:
           session.add(ModuleUser(
               module_id = new_module.module_id,
               user_id = user_id,
               role = role
           ))
        await session.refresh(new_module, attribute_names=["project"])
        return new_module
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"Database insert failed: {str(e)}")
        