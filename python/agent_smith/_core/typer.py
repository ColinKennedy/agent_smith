import dataclasses
import typing

ToolResultResponse = dict[str, str]  # TODO: Replace with something real later.
ToolResponse = dict[str, str]  # TODO: Replace with something real later.


class BaseMessage(dict[str, str]):
    def __init__(self, message: str, role: typing.Literal["system", "user"]) -> None:
        super().__init__(role=role, message=message)


@dataclasses.dataclass(frozen=True, kw_only=True)
class Tool:
    response: ToolResponse


@dataclasses.dataclass(frozen=True, kw_only=True)
class CompletionResponse:
    tool: Tool | None


class UserMessage(BaseMessage):
    def __init__(self, message: str):
        super().__init__(message=message, role="user")
