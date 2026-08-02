"""A basic AI agent wrapper."""

import typing

import ollama
import ollama._types

from . import commander, constant, memory, tooler, texter, typer


ToolsRegistryType = dict[str, typer.Tool]


class Agent:
    """A basic AI agent wrapper."""

    def __init__(self, model: str, tools: ToolsRegistryType) -> None:
        """Keep track of the AI model and any callable functions.

        Args:
            model:
                Some AI agent. Stick with models that are good at tool-calling
                (e.g. [Qwen3](https://huggingface.co/collections/Qwen/qwen3)).
            tools:
                All of the available functions that the AI model can run.

        """
        self._model = model

        self._auto_memory = False
        self._history: list[typer.BaseMessage] = []
        self._tools_registry = tools
        self._tool_store = tooler.Store()
        self._memory_database = memory.Database()  # TODO: This does nothing, fix later
        self._tools = [
            tooler.Tool(name=name, tool=tool, store=self._tool_store)
            for name, tool in self._tools_registry.items()
        ]

    def _append_assistant_response(self, response: ollama._types.ChatResponse) -> None:
        """Add `response` to the overall chat history.

        Args:
            response: Some AI's response to a user prompt.

        Raises:
            RuntimeError: If `response` has no text.

        """
        content = response.message.content

        if not content:
            raise RuntimeError(
                "The AI agent could not responds. Make sure your enironment is set up correctly!"
            )

        message = typer.AssistantMessage(content)
        self._history.append(message)

    def _memorize_if_needed(self, text: str) -> None:
        """Check `text` for 1-or-more facts and write them to the memory database.

        Args:
            text: A raw user prompt to consider.

        """
        raise RuntimeError("TODO: Finish")

    def initialize_system_messages(self, messages: list[str]) -> None:
        """Describe the identity of this AI (what are its constraints, its persona, etc).

        Args:
            messages: Any qualifying information for the AI.

        """
        self._history.clear()
        self._history.extend([typer.SystemMessage(message) for message in messages])

    def _is_auto_memory_enabled(self) -> bool:
        """If `True`, the AI will check for "things to remember" in every user prompt."""
        return self._auto_memory

    def has_tools(self, message: ollama._types.Message) -> bool:
        """Check if `message` needs to call at least one too.

        Args:
            message:
                A response from an AI. It may contain tool-call-requests, chat
                messages, and other things.

        Returns:
            If there's at least one tool to call, return `True`.

        """
        return bool(message.tool_calls)

    def call_tools(
        self,
        message: ollama._types.Message,
        stream: typing.Callable[..., typing.Any] | None = None,
    ) -> None:
        """Run all tools that the AI needs and keep track of their results.

        Args:
            message: The AI's response, which includes the tools to call.

        """

        def _do_nothing(*_: typing.Any, **__: typing.Any) -> None:
            return

        if stream:
            call_stream = stream
        else:
            call_stream = _do_nothing

        for tool in message.tool_calls or []:
            name = tool.function.name
            call_stream(f'Calling "{name}" tool.')
            call_function = self._tools_registry[name]
            result = call_function(tool.function.arguments)
            # TODO: How should tool errors be handled?

            # TODO: It's too expensive to write raw tool outputs but we do need
            # to at least mention what the tool outputs were. Maybe we can do
            # logic like "print it if we know it won't be expensive".
            #
            # For now let's just summarize that the tool was called.
            #
            self._history.append(
                typer.ToolMessage(
                    f'Tool "{name}" was called.',
                    thinking_content=f"Data:\n\n{texter.get_rich_text(self._tool_store.get_value(result))}",
                )
            )

    def chat(self, text: str) -> ollama._types.ChatResponse:
        """Send the user `text` prompt to the AI and get its response.

        Args:
            text: Some raw user CLI input.

        Returns:
            The response from the AI.

        """
        if self._is_auto_memory_enabled() or commander.is_memory_command(text):
            self._memorize_if_needed(commander.strip_memory_text(text))

        self._history.append(typer.UserMessage(text))

        response = ollama.chat(self._model, messages=self._history, tools=self._tools)
        self._append_assistant_response(response)

        return response

    def greet(self) -> None:
        """Ask the AI about itself and print the output to `stream`.

        Args:
            stream: Some I/O (logging, stdout, etc) to print to.

        Raises:
            RuntimeError: If the AI is unresponsive, it may get an invalid message.

        """
        response = ollama.chat(
            self._model,
            messages=[
                typer.SystemMessage(
                    "Please explain who you are and what you're meant to do."
                )
            ],
        )
        content = response.message.content

        if not content:
            raise RuntimeError(
                "The AI agent could not responds. Make sure your enironment is set up correctly!"
            )

        self._append_assistant_response(response)

    def set_memory_mode(self, value: constant.MemoryMode) -> None:
        """Remember `value` so we can use it to control write/recall behavior later.

        Args:
            value: The "memory" access policy.

        """
        self._auto_memory = value == constant.MemoryMode.AUTO
