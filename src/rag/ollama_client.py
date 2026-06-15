"""Ollama client for LLM interactions."""

import json
from typing import Dict, List, Optional, Generator, Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ..core.config import settings
from ..core.logger import logger


class OllamaClient:
    """Client for interacting with Ollama API."""
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None
    ):
        """
        Initialize Ollama client.
        
        Args:
            base_url: Ollama API base URL
            model: Model to use
            timeout: Request timeout
        """
        self.base_url = base_url or settings.ollama.base_url
        self.model = model or settings.ollama.model
        self.timeout = timeout or settings.ollama.timeout
        
        # Setup session
        self.session = self._setup_session()
        
        # Verify model availability
        self._verify_model()
        
    def _setup_session(self) -> requests.Session:
        """Setup requests session with retries."""
        session = requests.Session()
        retry = Retry(
            total=3,
            read=3,
            connect=3,
            backoff_factor=0.3,
            status_forcelist=(500, 502, 504)
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount('http://', adapter)
        session.mount('https://', adapter)
        return session
        
    def _verify_model(self):
        """Verify that the model is available in Ollama."""
        try:
            response = self.session.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            
            models = response.json().get("models", [])
            model_names = [m.get("name") for m in models]
            
            if self.model not in model_names:
                logger.warning(
                    f"Model '{self.model}' not found in Ollama. "
                    f"Available models: {model_names}"
                )
                logger.info(f"Attempting to pull model '{self.model}'...")
                self._pull_model()
                
        except Exception as e:
            logger.error(f"Error verifying Ollama model: {str(e)}")
            raise
            
    def _pull_model(self):
        """Pull the model from Ollama."""
        try:
            response = self.session.post(
                f"{self.base_url}/api/pull",
                json={"name": self.model},
                stream=True,
                timeout=None  # No timeout for model pulling
            )
            response.raise_for_status()
            
            # Stream the progress
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    status = data.get("status", "")
                    logger.info(f"Pulling model: {status}")
                    
            logger.info(f"Successfully pulled model '{self.model}'")
            
        except Exception as e:
            logger.error(f"Error pulling model '{self.model}': {str(e)}")
            raise
            
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False,
        **kwargs
    ) -> str | Generator[str, None, None]:
        """
        Generate text using Ollama.
        
        Args:
            prompt: User prompt
            system_prompt: System prompt
            temperature: Generation temperature
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response
            **kwargs: Additional generation parameters
            
        Returns:
            Generated text or generator for streaming
        """
        # Prepare request payload
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": stream,
            "options": {
                "temperature": temperature or settings.ollama.temperature,
                "num_predict": max_tokens or settings.ollama.max_tokens,
                **kwargs
            }
        }
        
        # Add system prompt if provided
        if system_prompt:
            payload["system"] = system_prompt
            
        try:
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json=payload,
                stream=stream,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            if stream:
                return self._stream_response(response)
            else:
                result = response.json()
                return result.get("response", "")
                
        except Exception as e:
            logger.error(f"Error generating text: {str(e)}")
            raise
            
    def _stream_response(self, response: requests.Response) -> Generator[str, None, None]:
        """
        Stream response from Ollama.
        
        Args:
            response: Streaming response
            
        Yields:
            Generated text chunks
        """
        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line)
                    if "response" in data:
                        yield data["response"]
                except json.JSONDecodeError:
                    logger.warning(f"Failed to decode JSON: {line}")
                    
    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False,
        **kwargs
    ) -> str | Generator[str, None, None]:
        """
        Chat completion using Ollama.
        
        Args:
            messages: List of chat messages
            temperature: Generation temperature
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response
            **kwargs: Additional generation parameters
            
        Returns:
            Generated text or generator for streaming
        """
        # Prepare request payload
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": temperature or settings.ollama.temperature,
                "num_predict": max_tokens or settings.ollama.max_tokens,
                **kwargs
            }
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/api/chat",
                json=payload,
                stream=stream,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            if stream:
                return self._stream_chat_response(response)
            else:
                result = response.json()
                return result.get("message", {}).get("content", "")
                
        except Exception as e:
            logger.error(f"Error in chat completion: {str(e)}")
            raise
            
    def _stream_chat_response(self, response: requests.Response) -> Generator[str, None, None]:
        """
        Stream chat response from Ollama.
        
        Args:
            response: Streaming response
            
        Yields:
            Generated text chunks
        """
        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line)
                    message = data.get("message", {})
                    if "content" in message:
                        yield message["content"]
                except json.JSONDecodeError:
                    logger.warning(f"Failed to decode JSON: {line}")
                    
    def format_prompt(
        self,
        query: str,
        context: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Format prompt for RAG.
        
        Args:
            query: User query
            context: Retrieved context
            system_prompt: Optional system prompt
            
        Returns:
            Formatted prompt
        """
        default_system = (
            "You are a helpful AI assistant. Use the following context to answer "
            "the user's question. If you cannot answer based on the context, say so."
        )
        
        system = system_prompt or default_system
        
        prompt = f"""System: {system}

Context:
{context}

Question: {query}

Answer: """
        
        return prompt
        
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the current model.
        
        Returns:
            Model information
        """
        try:
            response = self.session.get(f"{self.base_url}/api/show", json={"name": self.model})
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error getting model info: {str(e)}")
            return {}
            
    def list_models(self) -> List[str]:
        """
        List available models.
        
        Returns:
            List of model names
        """
        try:
            response = self.session.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            models = response.json().get("models", [])
            return [m.get("name") for m in models]
        except Exception as e:
            logger.error(f"Error listing models: {str(e)}")
            return []




