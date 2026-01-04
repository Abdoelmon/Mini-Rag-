from ..LLMInterface import LLMInterface
from ..LLMEnums import DocumentTypeEnum
import logging
from typing import List, Union

from transformers import pipeline
from sentence_transformers import SentenceTransformer

class HFProvider(LLMInterface):

    def __init__(
        self,
        default_input_max_characters: int = 1000,
        default_generation_max_output_tokens: int = 300,
        default_generation_temperature: float = 0.1,
    ):
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None

        self.text_generator = None
        self.embedding_model = None

        self.logger = logging.getLogger(__name__)

    # =========================
    # Model Setters
    # =========================
    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id
        self.text_generator = pipeline(
            "text2text-generation",
            model=model_id
        )

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size
        self.embedding_model = SentenceTransformer(model_id)

    # =========================
    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()

    # =========================
    # Text Generation
    # =========================
    def generate_text(
        self,
        prompt: str,
        chat_history: list = [],
        max_output_tokens: int = None,
        temperature: float = None,
    ):
        if not self.text_generator:
            self.logger.error("Generation model not set")
            return None

        max_output_tokens = max_output_tokens or self.default_generation_max_output_tokens

        result = self.text_generator(
            self.process_text(prompt),
            max_new_tokens=max_output_tokens,
            do_sample=True,
        )

        if not result:
            self.logger.error("HF generation failed")
            return None

        return result[0]["generated_text"]

    # =========================
    # Embeddings
    # =========================
    def embed_text(
        self,
        text: Union[str, List[str]],
        document_type: str = None,
    ):
        if not self.embedding_model:
            self.logger.error("Embedding model not set")
            return None

        if isinstance(text, str):
            text = [text]

        embeddings = self.embedding_model.encode(
            [self.process_text(t) for t in text],
            normalize_embeddings=True,
        )

        return embeddings.tolist()

    # =========================
    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "text": prompt,
        }
