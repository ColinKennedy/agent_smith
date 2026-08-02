import typing

_Types = typing.TypeVarTuple("_Types")


class _Signal(typing.Generic[*_Types]):
    def __init__(self) -> None:
        self._connections: list[typing.Callable[[*_Types], typing.Any]] = []

    def connect(self, caller: typing.Callable[[*_Types], typing.Any]) -> None:
        self._connections.append(caller)

    def emit(self, *values: *_Types) -> None:
        for connection in self._connections:
            connection(*values)


class StateManager:
    prompt_finished: _Signal[str] = _Signal()
