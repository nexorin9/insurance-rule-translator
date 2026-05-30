# src/llm package - re-export from insurance_translator for backwards compatibility
from insurance_translator.llm.translator import (
    TranslationResult,
    LLMTranslatorABC,
    MockTranslator,
    OpenAITranslator,
    AnthropicTranslator,
    create_translator,
)
from insurance_translator.llm.prompts import (
    SYSTEM_PROMPT,
    USER_PROMPT_TEMPLATE,
    FEW_SHOT_EXAMPLES,
    build_user_prompt,
    get_system_prompt,
    get_few_shot_examples,
)

__all__ = [
    "TranslationResult",
    "LLMTranslatorABC",
    "MockTranslator",
    "OpenAITranslator",
    "AnthropicTranslator",
    "create_translator",
    "SYSTEM_PROMPT",
    "USER_PROMPT_TEMPLATE",
    "FEW_SHOT_EXAMPLES",
    "build_user_prompt",
    "get_system_prompt",
    "get_few_shot_examples",
]