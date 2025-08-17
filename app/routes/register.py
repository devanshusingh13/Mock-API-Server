from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession 
from app.models.schemas import RegisterInput, RegisterRequest
import asyncio
from app.database.db import get_db
from app.database.db_mock_endpoint_service import save_mock_endpoint
from typing import Dict, Any
import json

router = APIRouter()

@router.post("/mockserver/register")
async def register_endpoint(register_data: RegisterInput, db: AsyncSession = Depends(get_db)):

    if isinstance(register_data, RegisterRequest):
        #normalize to list
        register_data = [register_data]

    registered = []

    for register in register_data:
        try:
            json.dumps(register.response_schema)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON schema format.")        

    #try:
    #    json.dumps(register.response_schema)
    #except json.JSONDecodeError:
    #    raise HTTPException(status_code=400, detail="Invalid JSON schema format.")

        new_mockserver_endpoint = await save_mock_endpoint(
            # session=db,
            db,
            project_name=register.project_name,
            module_name=register.module_name,
            user_id=register.user_id,
            role=register.role,
            schema=register.response_schema
        )

        await db.refresh(new_mockserver_endpoint, attribute_names=["project"])

        endpoint_id = f"{register.project_name}/{register.module_name}"

        registered.append({
            "endpoint_id": endpoint_id,
            "project_name": new_mockserver_endpoint.project.project_name,
            "module_name": new_mockserver_endpoint.module_name,
            #"response_schema": new_mockserver_endpoint.schema,
            "preserve_value": new_mockserver_endpoint.schema.get("preserve_value", []), 
            "created_at": new_mockserver_endpoint.created_at.isoformat()
        })

    return {
        "status": "success",
        "message": f"{len(registered)} endpoint(s) registered successfully.",
        "endpoint": registered
    }

@router.post ("/mockserver/register/upload-json", tags=["Register"])
async def register_from_json_file(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):

    if file.content_type != "application/json":
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a json file.")

    contents = await file.read()
    try:
        data = json.loads(contents)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format.")

    file_endpoints = data if isinstance(data, list) else [data]
    registered = []
    skipped = []

    for endpoint_data in file_endpoints:
        try:
            register = RegisterRequest(**endpoint_data)
            new_endpoints = await save_mock_endpoint(
                db,
                project_name=register.project_name,
                module_name=register.module_name,
                user_id=register.user_id,
                role=register.role,
                schema=register.response_schema
            )

            await db.refresh(new_endpoints, attribute_names=["project"])

            endpoint_id = f"{register.project_name}/{register.module_name}"

            registered.append({
                "endpoint_id": endpoint_id,
                "project_name": new_endpoints.project.project_name,
                "module_name": new_endpoints.module_name,
                #"response_schema": new_endpoint.schema,
                "preserve_value": new_endpoints.schema.get("preserve_value", []), 
                "created_at": new_endpoints.created_at.isoformat()
            })
        except HTTPException as e:
            if e.status_code == 409:
                skipped.append({
                    "endpoint_id": f"{endpoint_data.get('project_name')}/{endpoint_data.get('module_name')}",
                    "project_name": endpoint_data.get('project_name'),
                    "module_name": endpoint_data.get('module_name'),
                    "reason": "Already exists"
                })
            else:
                raise    

    return {
        "status": "success",
        "message": f"{len(registered)} endpoint(s) registered successfully.",
        "endpoint": registered,
        "skipped": skipped
    }
        