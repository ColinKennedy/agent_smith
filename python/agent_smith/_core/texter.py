"""General string pure-functions."""

import typing

from rich import console as console_


def get_elided_right(text: str, maximum: int = 88, ellipsis: str = "…") -> str:
    """If `text` is longer than `maximum`, replace the left side with `ellipsis`.

    Args:
        text: The raw tet to possible crop.
        maximum: The number characters to allow.
        ellipsis: The replacement characters if `text` is too long.

    Raises:
        ValueError: If `maximum` is too short for `ellipsis`.

    Returns:
        The original `text` or elided text. The returned text is always
        `maximum` characters or less.

    """
    if maximum < len(ellipsis):
        raise ValueError("maximum must be >= len(ellipsis)")

    if len(text) <= maximum:
        return text

    keep = maximum - len(ellipsis)

    return text[:keep] + ellipsis


def get_rich_text(data: typing.Any) -> str:
    """A "nice" view of `data`, basically it's a more useful `__repr__`.

    It handles indentation, newlines, and colors in the terminal.

    Args:
        data: Any Python data that can be printed.

    Returns:
        An exact reproduction of `data`.

    """
    console = console_.Console(record=True)
    console.print(data)

    return console.export_text()
