"""Any symbolic constants needed by multiple Python files for `agent_smith`."""

import enum


class EnvironmentVariable(enum.StrEnum):
    """All environment variables managed by `agent_smith`.

    The variables control how `agent_smith` runs and has access to.

    """

    MODULES_PATH = "AGENT_SMITH_MODULES"
