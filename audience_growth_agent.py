#!/usr/bin/env python3
"""
Audience Growth Agent — CLI entry point.

Implements Alex Hormozi's High-Influence Brand Building & Monetization SOP
across 6 phases: Brand Positioning, Content Strategy, Influence Engineering,
Video Structure, Operational Scaling, and Monetization.

Usage:
    python audience_growth_agent.py
    ANTHROPIC_API_KEY=sk-... python audience_growth_agent.py
"""

import os
import sys

# Allow running from repo root
sys.path.insert(0, os.path.dirname(__file__))

from src.audience_growth_agent import AudienceGrowthAgent

BANNER = """
╔══════════════════════════════════════════════════════════════════╗
║          AUDIENCE GROWTH AGENT — Hormozi SOP Framework          ║
╠══════════════════════════════════════════════════════════════════╣
║  Phases: Brand Positioning → Content Strategy → SPCL            ║
║          Video Structure → Agency Scaling → Monetization         ║
╠══════════════════════════════════════════════════════════════════╣
║  Commands: 'reset' (clear history) | 'quit' / 'exit'            ║
╚══════════════════════════════════════════════════════════════════╝
"""

WELCOME_MESSAGE = (
    "I'm your Audience Growth Agent, here to implement Alex Hormozi's "
    "High-Influence Brand Building & Monetization framework with you.\n\n"
    "To get started, tell me about your current situation:\n"
    "- What's your niche/topic area?\n"
    "- What platform(s) are you publishing on?\n"
    "- What's your current audience size?\n"
    "- What's your biggest challenge right now?\n\n"
    "The more context you give me, the more targeted my guidance will be."
)


def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print(
            "Error: ANTHROPIC_API_KEY environment variable not set.\n"
            "Set it with: export ANTHROPIC_API_KEY=sk-ant-...",
            file=sys.stderr,
        )
        sys.exit(1)

    print(BANNER)

    agent = AudienceGrowthAgent(api_key=api_key)

    print("Agent: ", end="", flush=True)
    print(WELCOME_MESSAGE)
    print()

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nExiting. Good luck building your audience!")
            break

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit", "q"):
            print("Exiting. Good luck building your audience!")
            break

        if user_input.lower() == "reset":
            agent.reset()
            print("Agent: Conversation reset. Tell me about your current situation.")
            print()
            continue

        print("\nAgent: ", end="", flush=True)
        try:
            agent.chat(user_input)
        except anthropic.APIConnectionError:
            print("\n[Error: Connection failed. Check your internet connection.]")
        except anthropic.AuthenticationError:
            print("\n[Error: Invalid API key.]")
            sys.exit(1)
        except anthropic.RateLimitError:
            print("\n[Error: Rate limit hit. Please wait a moment and try again.]")
        except KeyboardInterrupt:
            print("\n[Interrupted]")
        print()


if __name__ == "__main__":
    import anthropic  # noqa: F401 — imported here for error handling in main()
    main()
