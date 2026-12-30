"""Offline stand-in for the Anthropic SDK, used by test_scripts.py. It enforces the rules that matter to
compare.py: no sampling settings, reasoning counts toward max_tokens and is billed as output."""
from types import SimpleNamespace as NS

REASONING = {None: 1200, "low": 200, "medium": 1200, "high": 5000}
ANSWER = 300

class _Stream:
    def __init__(self, message): self.message = message
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def get_final_message(self): return self.message

class _Messages:
    def stream(self, model, max_tokens, messages, system=None, output_config=None, **extra):
        if extra: raise ValueError(f"400 unsupported parameters: {sorted(extra)}")
        if model == "model-down": raise RuntimeError("503 overloaded")
        prompt = messages[0]["content"]
        think = min(REASONING[(output_config or {}).get("effort")], max_tokens)
        answer = min(ANSWER, max_tokens - think)
        stop = "max_tokens" if think + answer < REASONING[(output_config or {}).get("effort")] + ANSWER else "end_turn"
        if "REFUSE" in prompt: answer, stop = 0, "refusal"
        content = [NS(type="thinking", thinking="")]
        if answer: content.append(NS(type="text", text=f"answer to {prompt}"))
        usage = NS(input_tokens=100, output_tokens=think + answer, output_tokens_details=NS(thinking_tokens=think))
        return _Stream(NS(content=content, usage=usage, stop_reason=stop))

class Anthropic:
    def __init__(self): self.messages = _Messages()
