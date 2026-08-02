import enum


_MEMORY_PREFIX = "#"


class ExitCommand(enum.StrEnum):
    exit = "/exit"
    quit = "/quit"


def is_memory_command(text: str) -> bool:
    return text.lstrip().startswith(_MEMORY_PREFIX)


def strip_memory_text(text: str) -> str:
    return text.lstrip().lstrip(_MEMORY_PREFIX)
