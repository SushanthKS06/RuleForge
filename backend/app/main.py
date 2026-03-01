from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

# Import API routers
from app.api.endpoints import rules, execution, llm

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# CORS Policy
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(rules.router, prefix=f"{settings.API_V1_STR}/rules", tags=["rules"])
app.include_router(execution.router, prefix=f"{settings.API_V1_STR}/execution", tags=["execution"])
app.include_router(llm.router, prefix=f"{settings.API_V1_STR}/llm", tags=["llm"])

@app.get("/healthz")
def health_check():
    return {"status": "ok", "environment": settings.ENVIRONMENT}
