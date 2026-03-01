from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any

from app.api import deps
from app.services.llm_assistant import LLMAssistantService, LLMDslOutput

router = APIRouter()

class GenerationRequest(BaseModel):
    natural_language_rule: str
    schema_hints: Optional[str] = None

@router.post("/generate", response_model=LLMDslOutput)
def generate_rule_dsl(
    request: GenerationRequest,
    current_user = Depends(deps.get_current_active_user)
) -> Any:
    """Generate generic Rule DSL from natural language using Groq LLM."""
    llm_service = LLMAssistantService()
    try:
        result = llm_service.generate_rule_from_text(
            text=request.natural_language_rule,
            schema_hints=request.schema_hints
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error connecting to LLM")
