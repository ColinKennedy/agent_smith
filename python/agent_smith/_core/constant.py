"""Any symbolic constants needed by multiple Python files for `agent_smith`."""

import enum


class EnvironmentVariable(enum.StrEnum):
    """All environment variables managed by `agent_smith`.

    The variables control how `agent_smith` runs and has access to.

    """

    MODULES_PATH = "AGENT_SMITH_MODULES"


class MemoryMode(enum.StrEnum):
    """The flags that control how and when an agent queries its memory.

    Attributes:
        AUTO:
            Whenever a user prompts, check it to see if the message contains anything
            that we should remember about the user. e.g. "Please do X, btw I like
            apples" would remember "the user like apples"
        EXPLICIT_ONLY:
            An agent only attempts to find and save facts about the user into memory if
            the user asks them to.

    """

    AUTO = "auto"
    EXPLICIT_ONLY = "explict_only"
