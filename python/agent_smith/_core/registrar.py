"""Handle finding and collecting agent tool definitions (and any other plugins)."""

import importlib
import logging
import os
import typing

from . import constant, texter


class _ToolDefinition(typing.TypedDict):
    description: str | None
    function: typing.Callable[..., typing.Any]
    tags: typing.Container[str]


_LOGGER = logging.getLogger(__name__)
_TOOLS: dict[str, _ToolDefinition] = {}


def initialize_all_tools(tools: str | None = None) -> None:
    """Load all of the tools and extensions that the user's environment defines.

    Args:
        tools:
            If defined, we use the Python namespace (dot-separated) paths
            and load them. Otherwise we search `$AGENT_SMITH_MODULES` for paths.

    """
    if tools:
        paths = tools
    else:
        variable = constant.EnvironmentVariable.MODULES_PATH

        if variable not in os.environ:
            _LOGGER.debug("Skipped loading tools. No $%s was defined.", variable)

            return

        paths = os.environ[variable]

    for namespace in paths.split(os.pathsep):
        module = importlib.import_module(namespace)

        if hasattr(module, "main"):
            module.main()


def _get_docstring_summary(caller: typing.Callable[..., typing.Any]) -> str | None:
    """Find a description for `caller` automatically if it has a docstring.

    Args:
        caller: Some callable Python function.

    Returns:
        The found docstring summary, if any.

    """
    if not hasattr(caller, "__doc__"):
        return None

    # NOTE: [PEP257](https://peps.python.org/pep-0257) suggests that users
    # write a one-line summary so we grab it here.
    docstring = caller.__doc__

    if not docstring:
        return None

    first_line = docstring.strip().split("\n")[0]

    return texter.get_elided_right(first_line)


def register_tool(
    name: str,
    caller: typing.Callable[..., typing.Any],
    tags: typing.Container[str],
    description: str | None = None,
    force: bool = False,
) -> None:
    """Add `caller` under `name` to the available tools for `agent_smith` to run.

    Args:
        name:
            The name of the tool to run. This can be any text.
        caller:
            The function that should get called when the tool is requested.
        tags:
            Searchable categories for the tool. Use simple flat categories,
            e.g. `{"assistant", "boating", "ocean"}`.
        description:
            A concise explanation of what the tool does. If no description is given, we try to
        force:
            If `True`, add `name` even if it already exists. If `False`, fail instead.

    Raises:
        EnvironmentError: If `name` is already a registered tool and `force` is `False`.

    """
    if description is None:
        description = _get_docstring_summary(caller)

    if name in _TOOLS and not force:
        raise EnvironmentError(f'Name "{name}" is already a registered tool.')

    _TOOLS[name] = {"description": description, "function": caller, "tags": tags}
