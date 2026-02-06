import ollama

from . import typer


class Agent:
    def __init__(self, model: str) -> None:
        self._model = model
        self._history: list[typer.BaseMessage] = []

    def execute(self, tool: typer.Tool) -> typer.ToolResultResponse:
        raise RuntimeError("TODO: Write this")

    def chat(self, text: str) -> typer.CompletionResponse:
        self._history.append(typer.UserMessage(text))

        ollama.chat(self._model, messages=self._history, tools=self._tools)
        raise RuntimeError("TODO: Write this")
