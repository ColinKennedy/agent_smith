# mypy: disable-error-code="import-not-found, untyped-decorator"

import asyncio
import typing

import prompt_toolkit.application
import prompt_toolkit.key_binding
import prompt_toolkit.layout
import prompt_toolkit.layout.controls
import prompt_toolkit.widgets
import prompt_toolkit.formatted_text

from . import commander, eventer


_EXIT_COMMANDS = frozenset(item.value for item in commander.ExitCommand)


class LogBuffer:
    def __init__(self) -> None:
        self.bg_lines: list[str] = []  # background lines
        self.user_lines: list[str] = []  # pinned user-submitted lines
        self.scroll = 0  # scroll position (0 = follow)
        self.event_manager = eventer.StateManager()

    # TODO: Remove this later
    # def append_bg(self, line: str) -> None:
    #     self.bg_lines.append(line)

    def append_user(self, line: str) -> None:
        self.user_lines.append(line)
        self.set_scroll_to_follow()  # NOTE: #lways follow new user input

    def set_scroll_to_follow(self) -> None:
        self.scroll = 0

    def visible_text(self, height: int) -> str:
        if height <= 0:
            return ""

        # how many lines are reserved for user lines
        pinned = len(self.user_lines)
        space_for_bg = max(0, height - pinned)
        total_bg = len(self.bg_lines)

        # scroll applies to bg_lines only
        end = total_bg - self.scroll
        start = max(0, end - space_for_bg)
        visible_bg = self.bg_lines[start:end]

        # combine bg + pinned user lines
        return "\n".join(visible_bg + self.user_lines)


async def main(log: LogBuffer) -> None:
    input_box = prompt_toolkit.widgets.TextArea(
        height=2, prompt="> ", multiline=False, wrap_lines=False
    )

    log_control = prompt_toolkit.layout.controls.FormattedTextControl(text="")
    log_window = prompt_toolkit.layout.Window(
        content=log_control, wrap_lines=False, always_hide_cursor=True
    )

    keyboard = prompt_toolkit.key_binding.KeyBindings()
    # TODO: Do we actually need `state`? Can it be removed?
    state: dict[str, typing.Any] = {
        "application": None
    }  # NOTE: A mutable reference for inner functions

    @keyboard.add("c-c")
    @keyboard.add("c-q")
    def _(event: prompt_toolkit.key_binding.KeyPressEvent) -> None:
        event.app.exit()

    @keyboard.add("enter")
    def _(event: prompt_toolkit.key_binding.KeyPressEvent) -> None:
        text = input_box.text.strip()
        input_box.text = ""

        if not text:
            return

        if text in _EXIT_COMMANDS:
            event.app.exit()

            return

        log.event_manager.prompt_finished.emit(text)
        _update_log()

    @keyboard.add("pageup")
    def _(event: prompt_toolkit.key_binding.KeyPressEvent) -> None:
        log.scroll = min(log.scroll + 5, max(0, len(log.bg_lines) - 1))
        _update_log()

    @keyboard.add("pagedown")
    def _(event: prompt_toolkit.key_binding.KeyPressEvent) -> None:
        log.scroll = max(0, log.scroll - 5)
        _update_log()

    @keyboard.add("home")
    def _(event: prompt_toolkit.key_binding.KeyPressEvent) -> None:
        log.scroll = max(0, len(log.bg_lines) - 1)
        _update_log()

    @keyboard.add("end")
    def _(event: prompt_toolkit.key_binding.KeyPressEvent) -> None:
        log.scroll = 0
        _update_log()

    root = prompt_toolkit.layout.HSplit(
        [log_window, prompt_toolkit.layout.Window(height=1, char="-"), input_box]
    )

    # TYPING: I'm not sure why but `Application` is not known to mypy
    # but the other classes are.
    #
    application = prompt_toolkit.application.Application(  # type: ignore[var-annotated]
        layout=prompt_toolkit.layout.Layout(root, focused_element=input_box),
        key_bindings=keyboard,
        full_screen=True,
    )
    state["application"] = application

    def _update_log() -> None:
        # Get available height for log_window
        height = log_window.render_info.content_height if log_window.render_info else 10
        log_control.text = prompt_toolkit.formatted_text.ANSI(log.visible_text(height))
        application.invalidate()

    # TODO: Consider removing this later
    async def background_task() -> None:
        i = 0

        while True:
            await asyncio.sleep(0.5)

            # log.append_bg(f"[bg] tick {i}")
            i += 1
            _update_log()

    asyncio.create_task(background_task())

    await application.run_async()
