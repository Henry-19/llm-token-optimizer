"""Lightweight token optimization helpers (preservation masking and model routing)."""


def compress_context_safely(long_text: str, protected_terms: list[str]) -> str:
    """Compress background context while preserving protected tokens verbatim."""
    placeholders = {}
    for i, term in enumerate(protected_terms):
        tag = f"__PROTECTED_{i}__"
        placeholders[tag] = term
        long_text = long_text.replace(term, tag)

    compressed = " ".join(line.strip() for line in long_text.splitlines() if line.strip())
    for tag, original in placeholders.items():
        compressed = compressed.replace(tag, original)
    return compressed


def route_model(prompt: str, task_type: str) -> str:
    """Route requests to optimal model tier based on task complexity and prompt length."""
    heavy_tasks = {"architecture_design", "security_audit", "complex_reasoning"}
    # > 8000 chars (~2k+ tokens) risks attention loss on smaller models.
    if task_type in heavy_tasks or len(prompt) > 8000:
        return "pro-tier"
    return "flash-tier"
