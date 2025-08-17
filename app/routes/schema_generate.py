from fastapi import APIRouter, HTTPException
from app.models.schemas import SchemaGenerate
from app.services.llm_service import LLMService

router = APIRouter()

@router.post("/mockserver/generate-schema")
async def generate_schema(input: SchemaGenerate):
    try:
        llm = LLMService(mode="reverse")
        inferred_schema = llm.generate(input.response)
        return {
            **inferred_schema
        }
    except Exception as e:
        raise HTTPException(500, f"Schema inference error: {str(e)}")
      
  
        