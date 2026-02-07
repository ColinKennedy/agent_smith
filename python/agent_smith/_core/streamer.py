"""A basic "display to stdout" wrapper."""

import logging


class Stream(logging.Logger):
    """A basic "display to stdout" wrapper."""

    def __init__(self) -> None:
        """Setup output to go to stdout."""
        super().__init__("_agent_smith")
