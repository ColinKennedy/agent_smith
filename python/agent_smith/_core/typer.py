"""Any miscellaneous types to use internally."""

import typing


_MessageRoleType = typing.Literal["assistant", "system", "tool", "user"]
Tool = typing.Callable[..., typing.Any]


class BaseMessage(dict[str, str]):
    """Keep track of some generic `content`."""

    def __init__(
        self,
        content: str,
        role: _MessageRoleType,
    ) -> None:
        """Keep track of some generic `content`.

        Args:
            content: Some user prompt, AI response, or something to remember.
            role: An explanation of what `content` represents.

        """
        super().__init__(role=role, content=content)


class AssistantMessage(BaseMessage):
    """Whenever an AI responses to a user prompt."""

    def __init__(self, content: str) -> None:
        """Keep track of some AI response `content`.

        Args:
            content: Whatever an AI said back to the user, in response to their prompt.

        """
        super().__init__(content=content, role="assistant")


class SystemMessage(BaseMessage):
    """A special content to tell the AI how it should address a user whenever it responses."""

    def __init__(self, content: str) -> None:
        """Keep track of some system context `content`.

        Args:
            content: Identity, constraints, or other important information to remember.

        """
        super().__init__(content=content, role="system")


class ToolMessage(BaseMessage):
    """The result of a tool call (that we then feed back into an AI)."""

    def __init__(self, content: str, thinking_content: str | None = None) -> None:
        """The tool result as a `content`.

        Args:
            content:
                When an AI calls a tool, this is the structured results that we got back.
            thinking_content:
                Extra information to show to the user in the CLI
                if it is requested. This information is usually too large to show by
                default and the data could be passed to an AI but most likely won't be
                because it's too large.

        """
        super().__init__(content=content, role="tool")

        self._thinking_content = thinking_content


class UserMessage(BaseMessage):
    """Some user text, from the CLI or API."""

    def __init__(self, content: str) -> None:
        """Keep track of some user prompt `content`.

        Args:
            content: Direct user input to remember.

        """
        super().__init__(content=content, role="user")
