import json
import logging
from typing import Dict, Any, Optional
from pydantic import BaseModel, ValidationError, Field
from groq import Groq
from app.core.config import settings
from app.llm.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE, RETRY_PROMPT_TEMPLATE
from app.schemas.rule import RuleDSL, ActionsDSL

logger = logging.getLogger(__name__)

class LLMDslOutput(BaseModel):
    logic_group: Dict[str, Any]
    actions: list[Dict[str, Any]]
    explanation: str
    confidence_score: float = Field(ge=0.0, le=1.0)

class LLMAssistantService:
    def __init__(self):
        # Graceful fallback if no API key is provided
        self.api_key = settings.GROQ_API_KEY
        self.client = Groq(api_key=self.api_key) if self.api_key else None
        self.model = "llama-3.3-70b-versatile"

    def _call_groq_api(self, messages: list, temperature: float = 0.1) -> str:
        if not self.client:
            logger.warning("GROQ_API_KEY not set. Using deterministic fallback.")
            return self._deterministic_fallback()
            
        try:
            chat_completion = self.client.chat.completions.create(
                messages=messages,
                model=self.model,
                temperature=temperature,
                response_format={"type": "json_object"},
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            logger.error(f"Groq API Error: {str(e)}")
            return self._deterministic_fallback()

    def generate_rule_from_text(self, text: str, schema_hints: Optional[str] = None, max_retries: int = 2) -> LLMDslOutput:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT_TEMPLATE.format(
                natural_language_rule=text, 
                schema_hints=schema_hints or "None"
            )}
        ]

        attempt = 0
        last_error = ""

        while attempt <= max_retries:
            response_text = self._call_groq_api(messages)
            
            try:
                # 1. Parse JSON JSON
                data = json.loads(response_text)
                
                # 2. Strict Pydantic Validation against custom Output Schema
                parsed_output = LLMDslOutput(**data)
                
                # 3. Deep Domain validation (Ensure RuleDSL logic parses)
                RuleDSL(logic_group=parsed_output.logic_group)
                ActionsDSL(actions=parsed_output.actions)
                
                return parsed_output

            except (json.JSONDecodeError, ValidationError) as e:
                logger.warning(f"Validation failed on attempt {attempt}: {str(e)}")
                last_error = str(e)
                messages.append({"role": "assistant", "content": response_text})
                messages.append({
                    "role": "user", 
                    "content": RETRY_PROMPT_TEMPLATE.format(
                        error_message=last_error, 
                        natural_language_rule=text
                    )
                })
                attempt += 1

        raise ValueError(f"Failed to generate valid Rule DSL after {max_retries} attempts. Last error: {last_error}")

    def _deterministic_fallback(self) -> str:
        """Deterministic safety net if API is down or invalid"""
        return json.dumps({
            "logic_group": {
                "logic": "AND",
                "conditions": [
                    {"field": "testing.fallback", "operator": "eq", "value": True}
                ]
            },
            "actions": [
                {"action_type": "log", "params": {"message": "Deterministic fallback used."}}
            ],
            "explanation": "This is a deterministic fallback rule generated because the LLM API was unavailable or errored out.",
            "confidence_score": 0.0
        })
