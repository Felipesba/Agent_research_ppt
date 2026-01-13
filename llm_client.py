"""Cliente LLM que abstrai Anthropic e OpenAI."""
from typing import Generator, Optional
from config import settings

class LLMClient:
    """Cliente unificado para LLMs."""
    
    def __init__(self):
        self.provider = settings.llm_provider
        self.model = settings.llm_model
        self._client = None
        self._setup_client()
    
    def _setup_client(self):
        """Configura o cliente baseado no provider."""
        if self.provider == "anthropic":
            from anthropic import Anthropic
            self._client = Anthropic(api_key=settings.anthropic_api_key)
        elif self.provider == "openai":
            from openai import OpenAI
            self._client = OpenAI(api_key=settings.openai_api_key)
        else:
            raise ValueError(f"Provider não suportado: {self.provider}")
    
    def chat(
        self,
        system_prompt: str,
        user_message: str,
        context: Optional[str] = None,
        max_tokens: int = 8192,
    ) -> str:
        """Envia mensagem e retorna resposta completa."""
        
        # Adicionar contexto se fornecido
        full_message = user_message
        if context:
            full_message = f"""## Contexto de Análises Anteriores

{context}

---

## Solicitação Atual

{user_message}"""
        
        if self.provider == "anthropic":
            response = self._client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": full_message}]
            )
            return response.content[0].text
        
        elif self.provider == "openai":
            response = self._client.chat.completions.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": full_message}
                ]
            )
            return response.choices[0].message.content
    
    def chat_stream(
        self,
        system_prompt: str,
        user_message: str,
        context: Optional[str] = None,
        max_tokens: int = 8192,
    ) -> Generator[str, None, None]:
        """Envia mensagem e retorna resposta em streaming."""
        
        full_message = user_message
        if context:
            full_message = f"""## Contexto de Análises Anteriores

{context}

---

## Solicitação Atual

{user_message}"""
        
        if self.provider == "anthropic":
            with self._client.messages.stream(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": full_message}]
            ) as stream:
                for text in stream.text_stream:
                    yield text
        
        elif self.provider == "openai":
            stream = self._client.chat.completions.create(
                model=self.model,
                max_tokens=max_tokens,
                stream=True,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": full_message}
                ]
            )
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

# Singleton
llm_client = LLMClient()
