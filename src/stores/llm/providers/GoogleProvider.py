from ..LLMInterface import LLMInterface
import logging
from google import genai
from google.genai import types


class GoogleProvider(LLMInterface):
    def __init__(self, apikey: str, 
                 default_input_max_characters: int = 1000,
                 default_generation_max_output_tokens: int = 1000,
                 default_generation_temperature: float = 0.1):
        
        self.apikey = apikey
        
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature
        
        self.generation_model_id = None
        
        self.embedding_model_id = None
        self.embedding_size = None

        self.client = genai.Client(api_key=self.apikey)
        
        self.logger = logging.getLogger(__name__)
        
    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id
        
    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size
     
    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()
    
    def generate_text(self, prompt: str, chat_history: list=[], max_output_tokens: int = None, temperature: float = None):
        
        if not self.client:
            self.logger.error("Google GenAI client is not initialized.")
            return None
        
        if not self.embedding_model_id:
            self.logger.error("Embedding model ID is not set.")
            return None
        
        max_output_tokens = max_output_tokens if max_output_tokens  else self.default_generation_max_output_tokens
        temperature = temperature if temperature  else self.default_generation_temperature
        
        response = self.client.models.generate_content(
            model = self.generation_model_id,
            contents= self.process_text(prompt),
            config=types.GenerateContentConfig(
                temperature=temperature
            )
        )
        
        if not response or not response.text:
            self.logger.error("No response from Google GenAI API.")
            return None
        
        return response.text
    
    def generate_embedding(self, text: str):
        
        if not self.client:
            self.logger.error("Google GenAI client is not initialized.")
            return None
        
        if not self.embedding_model_id:
            self.logger.error("Embedding model ID is not set.")
            return None
        
        response = self.client.models.embed_content(
            model=self.embedding_model_id,
            texts=[self.process_text(text)]
        )
        
        if not response or not response.embeddings or len(response.embeddings) == 0:
            self.logger.error("No embedding returned from Google GenAI API.")
            return None
        
        return response.embeddings[0]
    
    
    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "content": self.process_text(prompt)
        }