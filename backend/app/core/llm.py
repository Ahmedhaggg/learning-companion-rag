"""
app.core.llm
~~~~~~~~~~~~~

Thin abstraction over LLM providers (Ollama, OpenRouter, etc.).

``LLMClient`` exposes a single async ``generate`` method that concrete
implementations will override.
"""


class LLMClient:
    """Stub LLM client.

    Subclasses (or this class itself, once implemented) should provide a
    concrete ``generate`` method that calls the configured LLM provider.
    """

    async def generate(self, prompt: str) -> str:
        """Send *prompt* to the LLM and return the generated text.

        Parameters
        ----------
        prompt:
            The user/system prompt to send.

        Returns
        -------
        str
            The model's textual response.

        Raises
        ------
        NotImplementedError
            Always — this is a skeleton placeholder.
        """
        raise NotImplementedError
