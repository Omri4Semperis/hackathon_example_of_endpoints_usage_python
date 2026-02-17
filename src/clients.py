from abc import ABC, abstractmethod
from typing import Optional, Iterator
from openai import AzureOpenAI
from openai.types.chat import ChatCompletion, ChatCompletionChunk


class BaseClient(ABC):
    """Base class for Azure OpenAI clients."""
    
    def __init__(
        self,
        api_key: str,
        endpoint: str = "https://ai-foundry-rnd-dev.cognitiveservices.azure.com/",
        api_version: str = "2024-12-01-preview"
    ):
        """Initialize the base client.
        
        Args:
            api_key: Azure OpenAI API key
            endpoint: Azure OpenAI endpoint URL
            api_version: API version to use
        """
        self.api_key = api_key
        self.endpoint = endpoint
        self.api_version = api_version
        self.client = AzureOpenAI(
            api_version=api_version,
            azure_endpoint=endpoint,
            api_key=api_key,
        )
    
    @property
    @abstractmethod
    def deployment(self) -> str:
        """Return the deployment name."""
        pass
    
    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return the model name."""
        pass
    
    @abstractmethod
    def _get_completion_params(self, **kwargs) -> dict:
        """Build completion parameters with model-specific defaults."""
        pass
    
    def create_completion(
        self,
        messages: list,
        **kwargs
    ) -> ChatCompletion:
        """Create a non-streaming chat completion.
        
        Args:
            messages: List of message dictionaries
            **kwargs: Additional parameters to override defaults
            
        Returns:
            ChatCompletion response
        """
        params = self._get_completion_params(**kwargs)
        params["messages"] = messages
        params["model"] = self.deployment
        
        return self.client.chat.completions.create(**params)
    
    def create_completion_stream(
        self,
        messages: list,
        **kwargs
    ) -> Iterator[ChatCompletionChunk]:
        """Create a streaming chat completion.
        
        Not supported by all models. Override in subclasses that support streaming.
        
        Args:
            messages: List of message dictionaries
            **kwargs: Additional parameters to override defaults
            
        Returns:
            Iterator of ChatCompletionChunk responses
            
        Raises:
            NotImplementedError: If streaming is not supported by this model
        """
        raise NotImplementedError(f"Streaming is not supported by {self.model_name}")
    
    def close(self):
        """Close the client connection."""
        self.client.close()


class GPT41NanoClient(BaseClient):
    """Client for GPT-4.1 Nano model."""
    
    @property
    def deployment(self) -> str:
        return "hackathon_gpt-4.1-nano"
    
    @property
    def model_name(self) -> str:
        return "gpt-4.1-nano"
    
    def _get_completion_params(self, **kwargs) -> dict:
        """Build completion parameters with GPT-4.1 Nano defaults."""
        params = {
            "max_completion_tokens": kwargs.get("max_completion_tokens", 13107),
            "temperature": kwargs.get("temperature", 1.0),
            "top_p": kwargs.get("top_p", 1.0),
            "frequency_penalty": kwargs.get("frequency_penalty", 0.0),
            "presence_penalty": kwargs.get("presence_penalty", 0.0),
        }
        # Remove None values
        return {k: v for k, v in params.items() if v is not None}
    
    def create_completion_stream(
        self,
        messages: list,
        **kwargs
    ) -> Iterator[ChatCompletionChunk]:
        """Create a streaming chat completion.
        
        Args:
            messages: List of message dictionaries
            **kwargs: Additional parameters to override defaults
            
        Returns:
            Iterator of ChatCompletionChunk responses
        """
        params = self._get_completion_params(**kwargs)
        params["messages"] = messages
        params["model"] = self.deployment
        params["stream"] = True
        
        return self.client.chat.completions.create(**params)


class GPT41MiniClient(BaseClient):
    """Client for GPT-4.1 Mini model."""
    
    @property
    def deployment(self) -> str:
        return "hackathon_gpt-4.1-mini"
    
    @property
    def model_name(self) -> str:
        return "gpt-4.1-mini"
    
    def _get_completion_params(self, **kwargs) -> dict:
        """Build completion parameters with GPT-4.1 Mini defaults."""
        params = {
            "max_completion_tokens": kwargs.get("max_completion_tokens", 13107),
            "temperature": kwargs.get("temperature", 1.0),
            "top_p": kwargs.get("top_p", 1.0),
            "frequency_penalty": kwargs.get("frequency_penalty", 0.0),
            "presence_penalty": kwargs.get("presence_penalty", 0.0),
        }
        # Remove None values
        return {k: v for k, v in params.items() if v is not None}
    
    def create_completion_stream(
        self,
        messages: list,
        **kwargs
    ) -> Iterator[ChatCompletionChunk]:
        """Create a streaming chat completion.
        
        Args:
            messages: List of message dictionaries
            **kwargs: Additional parameters to override defaults
            
        Returns:
            Iterator of ChatCompletionChunk responses
        """
        params = self._get_completion_params(**kwargs)
        params["messages"] = messages
        params["model"] = self.deployment
        params["stream"] = True
        
        return self.client.chat.completions.create(**params)


class GPT5MiniClient(BaseClient):
    """Client for GPT-5 Mini model.
    
    Note: GPT-5 Mini does not support streaming.
    """
    
    @property
    def deployment(self) -> str:
        return "hackathon_gpt-5-mini"
    
    @property
    def model_name(self) -> str:
        return "gpt-5-mini"
    
    def _get_completion_params(self, **kwargs) -> dict:
        """Build completion parameters with GPT-5 Mini defaults.
        
        GPT-5 Mini does not support temperature, top_p, frequency_penalty, 
        or presence_penalty parameters.
        """
        params = {
            "max_completion_tokens": kwargs.get("max_completion_tokens", 16384),
        }
        # Remove None values
        return {k: v for k, v in params.items() if v is not None}
