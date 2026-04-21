from dataclasses import dataclass


def count_tokens(text: str, model: str) -> int:
    if not text:
        return 0

    try:
        import tiktoken

        try:
            encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            encoding = tiktoken.get_encoding("cl100k_base")

        return len(encoding.encode(text))
    except Exception:
        # Fallback when tiktoken is unavailable in the runtime.
        return max(1, len(text) // 4)


@dataclass
class RequestTokenUsage:
    embedding_tokens: int = 0
    llm_prompt_tokens: int = 0
    llm_completion_tokens: int = 0
    llm_total_tokens: int = 0

    def add_embedding_tokens(self, token_count: int) -> None:
        self.embedding_tokens += max(0, token_count)

    def add_llm_usage(self, prompt_tokens: int = 0, completion_tokens: int = 0, total_tokens: int = 0) -> None:
        self.llm_prompt_tokens += max(0, prompt_tokens)
        self.llm_completion_tokens += max(0, completion_tokens)

        if total_tokens:
            self.llm_total_tokens += max(0, total_tokens)
        else:
            self.llm_total_tokens += max(0, prompt_tokens) + max(0, completion_tokens)

    @property
    def final_total_tokens(self) -> int:
        return self.embedding_tokens + self.llm_total_tokens

    def print_summary(self, route_name: str) -> None:
        print(f"[{route_name}] Embedding tokens: {self.embedding_tokens}")
        print(f"[{route_name}] gpt-4o-mini prompt tokens: {self.llm_prompt_tokens}")
        print(f"[{route_name}] gpt-4o-mini completion tokens: {self.llm_completion_tokens}")
        print(f"[{route_name}] gpt-4o-mini total tokens: {self.llm_total_tokens}")
        print(f"[{route_name}] Final total tokens: {self.final_total_tokens}")
