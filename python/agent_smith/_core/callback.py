"""Any cross AI-UI related functions.

Try to keep this module as simple as possible and prefer to have
important business logic live discretely in the AI or UI.

"""

from . import ai, renderer


def on_prompt_finished(agent: ai.Agent, buffer: renderer.LogBuffer, text: str) -> None:
    """Add `text` to `agent` and call extra tools as-needed.

    This function is called as soon as the user presses `<CR>` to submit their prompt.

    Args:
        agent: The AI agent to modify.
        buffer: A UI interface to update with new `text`.
        text: The user's raw prompt to store and process.

    """
    response = agent.chat(text)
    message = response.message

    if message.content:
        buffer.append_user(message.content)

    if agent.has_tools(message):
        agent.call_tools(message, stream=buffer.append_user)
