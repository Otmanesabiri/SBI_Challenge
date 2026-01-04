import os
import logging
from openai import OpenAI, AzureOpenAI

class LLMClient:
    def __init__(self):
        self.client = None
        self.model = None
        self.provider = None
        self._setup_client()

    def _setup_client(self):
        # Check for Azure
        azure_key = os.getenv("AZURE_OPENAI_API_KEY")
        azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        azure_deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
        
        if azure_key and azure_endpoint and azure_deployment:
            self.client = AzureOpenAI(
                api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
                azure_endpoint=azure_endpoint,
                api_key=azure_key,
            )
            self.model = azure_deployment
            self.provider = "azure"
            logging.info(f"[LLM] Initialized Azure OpenAI with deployment={self.model}")
            return

        # Check for OpenAI / Compatible (e.g. Ollama with OpenAI compat, or vLLM)
        api_key = os.getenv("OPENAI_API_KEY")
        base_url = os.getenv("OPENAI_BASE_URL")
        model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

        if api_key:
            self.client = OpenAI(
                api_key=api_key,
                base_url=base_url
            )
            self.model = model
            self.provider = "openai"
            logging.info(f"[LLM] Initialized OpenAI compatible client with model={self.model}, base_url={base_url}")
            return
        
        # Fallback to legacy Ollama if needed, or just log warning
        logging.warning("[LLM] No valid configuration found (Azure or OpenAI).")

    def chat(self, messages, max_tokens=512, temperature=0.7):
        if not self.client:
            return "Error: LLM client not initialized."
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logging.error(f"[LLM] Error during chat completion: {e}")
            return f"Error: {e}"

    def chat_stream(self, messages, max_tokens=512, temperature=0.7):
        """Yields chunks of text from the LLM."""
        if not self.client:
            yield "Error: LLM client not initialized."
            return
        
        try:
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                stream=True
            )
            for chunk in stream:
                if chunk.choices:
                    delta = chunk.choices[0].delta
                    if delta.content:
                        yield delta.content
        except Exception as e:
            logging.error(f"[LLM] Error during stream completion: {e}")
            yield f"Error: {e}"
