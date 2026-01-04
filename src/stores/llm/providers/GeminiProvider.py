from ..LLMInterface import LLMInterface
from ..LLMEnums import DocumentTypeEnum, GeminiEnums
import logging
from typing import List, Union
import google.genai as genai
from google.genai import types


class GeminiProvider(LLMInterface):

    def __init__(self, api_key: str,
                 default_input_max_characters: int = 1000,
                 default_generation_max_output_tokens: int = 1000,
                 default_generation_temperature: float = 0.1):
        
        self.api_key = api_key
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None

        # Initialize the actual Client object
        self.client = genai.Client(api_key=self.api_key)
        self.enums = GeminiEnums
        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()

    def generate_text(self, prompt: str, chat_history: list = [], max_output_tokens: int = None,
                  temperature: float = None):

                if not self.generation_model_id:
                    self.logger.error("Generation model for Gemini was not set")
                    return None

                # تنظيف الـ chat_history للتأكد من الأدوار (Roles)
                cleaned_history = []
                for msg in chat_history:
                    # تحويل أي دور غير 'user' إلى 'model'
                    role = "user" if msg.get("role") == "user" else "model"
                    cleaned_history.append({
                        "role": role,
                        "parts": msg.get("parts", [{"text": msg.get("content", "")}])
                    })

                config = types.GenerateContentConfig(
                    max_output_tokens=max_output_tokens or self.default_generation_max_output_tokens,
                    temperature=temperature or self.default_generation_temperature,
                )

                # الـ prompt الجديد لازم يكون 'user'
                current_message = {"role": "user", "parts": [{"text": self.process_text(prompt)}]}
                
                # دمج التاريخ مع الرسالة الحالية
                contents = cleaned_history + [current_message]

                try:
                    response = self.client.models.generate_content(
                        model=self.generation_model_id,
                        contents=contents,
                        config=config
                    )
                    return response.text
                except Exception as e:
                    self.logger.error(f"Error while generating text with Gemini: {e}")
                    return None

    def embed_text(self, text: Union[str, List[str]], document_type: str = None):
        if not self.embedding_model_id:
            self.logger.error("Embedding model for Gemini was not set")
            return None

        if isinstance(text, str):
            text = [text]

        # Determine task type for embeddings
        task_type = "RETRIEVAL_DOCUMENT"
        if document_type == DocumentTypeEnum.QUERY:
            task_type = "RETRIEVAL_QUERY"

        try:
            # New SDK uses list of strings for 'content'
            response = self.client.models.embed_content(
                model=self.embedding_model_id,
                contents=[self.process_text(t) for t in text],
                config=types.EmbedContentConfig(task_type=task_type)
            )
            # Return list of vectors
            return [e.values for e in response.embeddings]
        except Exception as e:
            self.logger.error(f"Error while embedding text with Gemini: {e}")
            return None

    def construct_prompt(self, prompt: str, role: str):
        """
        Constructs a message object compatible with Gemini's content structure.
        """
        return {
            "role": role,
            "parts": [{"text": prompt}]
        }