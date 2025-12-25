from ..LLMInterface import LLMInterface
from ..LLMEnums import CohereEnums, DocumentTypeEnums
import logging
import cohere

class CoHereProvider(LLMInterface):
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

        self.client = cohere.Client(api_key=self.apikey)
        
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
            self.logger.error("CoHere client is not initialized.")
            return None
        
        if not self.embedding_model_id:
            self.logger.error("Embedding model ID is not set.")
            return None
        max_output_tokens = max_output_tokens if max_output_tokens  else self.default_generation_max_output_tokens
        temperature = temperature if temperature  else self.default_generation_temperature
        
        response = self.client.chat(
            model = self.generation_model_id,
            chat_history = chat_history,
            message = self.process_text(prompt),
            max_tokens = max_output_tokens,
            temperature = temperature
        )
        
        if not response or not response.text:
            self.logger.error("No response from CoHere API.")
            return None
        
        return response.text
        
        
    def embed_text(self, text: str, document_type: str= None):
        if not self.client:
            self.logger.error("CoHere client is not initialized.")
            return None

        if not self.embedding_model_id:
            self.logger.error("Embedding model ID is not set.")
            return None

        input_type = CohereEnums.DOCUMENT
        if document_type == DocumentTypeEnums.QUERY:
            input_type = CohereEnums.QUERY
            
        response = self.client.embed(
            model = self.embedding_model_id,
            texts = [self.process_text(text)],
            input_type = input_type,
        )
        
        if not response or not response.embeddings or not response.embeddings.float:
            self.logger.error("Error while embedding text with CoHere.")
            return None
        
        return response.embeddings.float[0]
    
    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "text": self.process_text(prompt)
        }