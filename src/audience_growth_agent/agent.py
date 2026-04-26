"""Core agent logic for the Audience Growth Agent."""

import json

import anthropic

from .sop import SYSTEM_PROMPT
from .tools import ALL_TOOLS

MODEL = "claude-opus-4-7"

# Build raw tool definitions from BetaFunctionTool wrappers
_TOOL_DEFS = [
    {
        "name": t.name,
        "description": t.description,
        "input_schema": t.input_schema,
    }
    for t in ALL_TOOLS
]

_TOOL_MAP = {t.name: t.func for t in ALL_TOOLS}


def _run_tool(name: str, tool_input: dict) -> str:
    func = _TOOL_MAP.get(name)
    if not func:
        return json.dumps({"error": f"Unknown tool: {name}"})
    try:
        result = func(**tool_input)
        return json.dumps(result, indent=2)
    except Exception as exc:
        return json.dumps({"error": str(exc)})


class AudienceGrowthAgent:
    """Interactive multi-turn agent implementing the Hormozi audience growth SOP."""

    def __init__(self, api_key: str | None = None):
        self.client = anthropic.Anthropic(api_key=api_key)
        # Full message history, including tool-use blocks for proper continuity
        self.messages: list[dict] = []
        self._system = [
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ]

    def chat(self, user_message: str) -> str:
        """Send a message, stream the response (including tool calls), return final text."""
        self.messages.append({"role": "user", "content": user_message})

        final_text = ""

        while True:
            with self.client.messages.stream(
                model=MODEL,
                max_tokens=8192,
                thinking={"type": "adaptive"},
                system=self._system,
                tools=_TOOL_DEFS,
                messages=self.messages,
            ) as stream:
                turn_text = ""
                for event in stream:
                    if (
                        event.type == "content_block_delta"
                        and event.delta.type == "text_delta"
                    ):
                        print(event.delta.text, end="", flush=True)
                        turn_text += event.delta.text

                response = stream.get_final_message()

            if turn_text:
                final_text += turn_text

            # Append assistant turn (may include tool_use blocks) to history
            self.messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                print()
                break

            if response.stop_reason == "tool_use":
                if turn_text:
                    print()  # newline after any streamed text before tool output

                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        print(f"  → [{block.name}]", flush=True)
                        result_str = _run_tool(block.name, block.input)
                        tool_results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": result_str,
                            }
                        )

                self.messages.append({"role": "user", "content": tool_results})
                continue

            # Any other stop reason — exit loop
            print()
            break

        return final_text

    def reset(self) -> None:
        """Clear conversation history."""
        self.messages = []

    @property
    def turn_count(self) -> int:
        return sum(1 for m in self.messages if m["role"] == "user")
