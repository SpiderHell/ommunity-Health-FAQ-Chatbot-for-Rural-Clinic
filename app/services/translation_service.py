"""Multilingual translation service for Hindi and English."""
from typing import Optional
from langdetect import detect
from googletrans import Translator
from app.models.schemas import Language
from app.config import get_settings

settings = get_settings()


class TranslationService:
    """Service for detecting language and translating between Hindi and English."""

    def __init__(self):
        self.translator = Translator()

    def detect_language(self, text: str) -> Language:
        """Detect the language of input text."""
        try:
            detected = detect(text)
            if detected == "hi":
                return Language.HINDI
            elif detected == "en":
                return Language.ENGLISH
            return Language.UNKNOWN
        except:
            return Language.UNKNOWN

    async def translate_to_english(self, text: str) -> str:
        """Translate Hindi text to English for processing."""
        if not settings.enable_hindi:
            return text

        try:
            result = self.translator.translate(text, src="hi", dest="en")
            return result.text
        except Exception:
            return text  # Fallback to original

    async def translate_to_hindi(self, text: str) -> str:
        """Translate English answer to Hindi for response."""
        if not settings.enable_hindi:
            return None

        try:
            result = self.translator.translate(text, src="en", dest="hi")
            return result.text
        except Exception:
            return None

    async def translate_if_needed(self, text: str, target_lang: Language) -> str:
        """Translate text to target language if needed."""
        if target_lang == Language.HINDI:
            return await self.translate_to_hindi(text)
        return text


_translation_service: Optional[TranslationService] = None

def get_translation_service() -> TranslationService:
    global _translation_service
    if _translation_service is None:
        _translation_service = TranslationService()
    return _translation_service
