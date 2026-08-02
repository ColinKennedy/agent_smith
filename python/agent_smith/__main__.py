"""The main CLI for `agent_smith`.

## How To Run:
```sh
python -m agent_smith
```

"""

import argparse
import asyncio
import dataclasses
import functools
import os
import sys


from ._core import ai, callback, constant, registrar, renderer


_MODEL = "qwen3:8b"  # TODO: Try out qwen3:14b or rjmalagon/qwen3:14b-q8_0


@dataclasses.dataclass(frozen=True, kw_only=True)
class _ParsedArguments:
    """All user-provided `agent_smith` configuration data.

    Args:
        modules:
            All Python dot-separated namespaces to import and load.
        memory_mode:
            Describe how persistent memories should be stored (e.g. "always
            look for memories vs only store memories when the user asks.")

    """

    modules: str | None
    memory_mode: constant.MemoryMode


def _get_tools() -> ai.ToolsRegistryType:
    """Get all registered AI-related callable functions."""

    # TODO: Add real tools later
    def _get_weather(city: str) -> str:
        """Lookup weather conditions for some city on Earth.

        Args:
            city: Some locale. e.g. `"Los Angeles"`.

        Returns:
            The current weather at `city`.

        """
        return f"get_weather(<{city}>)"

    return {"get_weather": _get_weather}


def _initialize_agent() -> ai.Agent:
    """Make an AI agent so we can call it later."""
    return ai.Agent(model=_MODEL, tools=_get_tools())


def _parse_arguments(text: list[str]) -> _ParsedArguments:
    """Parse the user's CLI input and convert it to types that Python understands.

    Args:
        text:
            The user text when `agent_smith` starts up. This function should
            only be called once on-start-up.

    Returns:
        The parsed data.

    """
    parser = argparse.ArgumentParser(
        description="An AI Agent that can do things for you!"
    )
    parser.add_argument(
        "--modules",
        default=os.getenv(constant.EnvironmentVariable.MODULES_PATH.value),
        help="The Python modules to look for + import `agent_smith` tools and plugins.",
    )
    parser.add_argument(
        "--memory-mode",
        choices=[value.value for value in constant.MemoryMode],
        default=constant.MemoryMode.EXPLICIT_ONLY.value,
        type=constant.MemoryMode,
        help="Memorize information so it can be retrieved later. "
        f'"{constant.MemoryMode.AUTO.value}" mode will check your prompts for things to remember.',
    )
    namespace = parser.parse_args(text)

    return _ParsedArguments(
        modules=namespace.modules, memory_mode=namespace.memory_mode
    )


def _main(text: list[str]) -> None:
    """Start the agent loop.

    Args:
        text: Raw user input from the CLI.

    """
    namespace = _parse_arguments(text)
    registrar.initialize_all_tools(namespace.modules)
    # stream = streamer.Stream()
    agent = _initialize_agent()
    agent.initialize_system_messages(
        ["You are a weather reporter. Tell us about the weather!"]
    )

    agent.set_memory_mode(namespace.memory_mode)
    agent.greet()
    buffer = renderer.LogBuffer()
    buffer.event_manager.prompt_finished.connect(
        functools.partial(callback.on_prompt_finished, agent)
    )

    asyncio.run(renderer.main(buffer))


def main(text: list[str]) -> None:
    """Start the agent loop.

    Args:
        text: Raw user input from the CLI.

    """
    try:
        _main(text)
    except KeyboardInterrupt:
        # NOTE: The user exited the CLI.
        return


if __name__ == "__main__":
    main(sys.argv[1:])
