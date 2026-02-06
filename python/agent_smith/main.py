import sys

import ollama

from ._core import ai, typer


_MODEL = "qwen3:8b"  # TODO: Try out qwen3:14b or rjmalagon/qwen3:14b-q8_0


def _get_user_input() -> str:
    return input("State your desire: ")


def _initialize_agent() -> ai.Agent:
    return ai.Agent(model=_MODEL)


def _main(text: list[str] | None=None) -> None:
    """Start the agent loop.

    Args:
        text: Raw user input.

    """
    agent = _initialize_agent()

    while True:
        user_input = _get_user_input()
        response = agent.chat(user_input)

        if response.tool:
            agent.execute(response.tool)


if __name__ == "__main__":
    _main(sys.argv[1:])
