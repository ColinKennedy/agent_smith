"""A way to support tools with big argument/return payloads without working too hard.

See [MemoryStore][] for details.

"""

import dataclasses
import typing
import uuid

from . import typer


_ArtifactHash = str
_ArtifactResponseType = typing.NewType("_ArtifactResponseType", _ArtifactHash)
_ArtifactPayloadType = typing.Any
# TODO: Ideally this would be something like `RawRequest | ArtifactRequest` but I don't
# know how to spec that out yet
#
_ToolRequestType = typing.Any
_RequestPayloadType = typing.Any
_Return = typing.TypeVar("_Return")


@dataclasses.dataclass(frozen=True, kw_only=True)
class _ArtifactData:
    """Some raw payload data to keep track of.

    Attributes:
        name: A "nice name" to refer to the data. Usually it's just the tool name.
        value: Some tool-call data that we want to remember for later.

    """

    name: str
    value: _ArtifactPayloadType


class MemoryStore:
    """An in-memory artifact storage.

    AIs can call external tools but the tools may return very large amounts of
    data. Instead of passing that data back to the user (or to another tool),
    we create a UUID that points to the data. So tools can get/put as much data
    as they need without driving up token costs for the AI.

    """

    def __init__(self) -> None:
        """Keep track in-memory of any artifacts so we can query them later."""
        self._storage: dict[_ArtifactHash, _ArtifactData] = {}

    def get_value(self, identifier: _ArtifactHash) -> _ArtifactPayloadType:
        """Unpack `identifier` to the real, raw data.

        Args:
            identifier: Some UUID to query.

        Returns:
            The found, raw data.

        """
        return self._storage[identifier].value

    def put(self, name: str, value: _ArtifactPayloadType) -> _ArtifactHash:
        """Keep track of `value` under a UUID artifact.

        Args:
            name: The UUID will contain this prefix.
            value: The real, raw data that this artifact points to.

        Returns:
            The UUID reference (use this with your AI models).

        """
        identifier: _ArtifactHash = f"tool_{name}_{uuid.uuid4().hex[:12]}"
        artifact = _ArtifactData(name=name, value=value)
        self._storage[identifier] = artifact

        return identifier


class Tool:
    """Wrap a runnable `tool` so it interacts with AI models more easily.

    Tools can have very verbose output which make them unsafe to run in AIs. So
    instead of passing the raw data from tool to too, we store a reference to
    the data that the AI can pass around and we unpack that just before the
    tool gets called.

    """

    def __init__(self, name: str, tool: typer.Tool, store: MemoryStore) -> None:
        """Wrap a runnable `tool` with artifact `store` capabilities.

        Args:
            name: The name of the tool.
            tool: The way to call the tool.
            store: Some artifact storage, usually an external database like [MemoryStore][].

        """
        self._name = name
        self._tool = tool
        self._store = store

    def __call__(self, data: _ToolRequestType) -> _ArtifactResponseType:
        """Expand `data` and call the tool with it.

        Args:
            data:
                Some input that was given to the AI model to call. This could be raw
                tool data or it could be a reference to an artifact that we need to
                "expand" and pass instead.

        Returns:
            When a tool completes, we return a reference to the tool's response.

        """
        value = self._store.get_value(data)
        result = self._tool(value)
        identifier = self._store.put(name=self._name, value=result)

        return _ArtifactResponseType(identifier)

    def __rich_repr__(self) -> typing.Generator[tuple[str, typing.Any], None, None]:
        """Describe how to instantiate this instance."""
        yield "name", self._name
        yield "tool", self._tool
        yield "store", self._store
