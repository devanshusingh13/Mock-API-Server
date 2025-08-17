from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routes import register, mock_response, schema_generate, auth
from app.database.db_init import initialize_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    await initialize_db()
    yield

app = FastAPI(
    title="MockVerse API",
    description="Generate mock data or infer JSON schema using LLM",
    version="1.0",
    lifespan=lifespan
)    

app.include_router(register.router, tags=["Register"])
app.include_router(mock_response.router, tags=["Mock Response"])
app.include_router(schema_generate.router, tags=["Reverse Schema Inference"])
app.include_router(auth.router, tags=["Auth"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)