# TODO: This whole class is a stub and WIP, make it real later
class Database:
    def get(self, prompt: str) -> None:
        # TODO: This logic probably needs to be something like "fail if it isn't a good match."
        # TODO: Also maybe it will need to segment the prompt into subsections, using an SLM.
        # TODO: Also may want to consider making an FAQ, to skip LLM calls for simple things. e.g. "how do I store a memory"
        raise RuntimeError("TODO:")

    def put(self, key: str, value: str) -> None:
        raise RuntimeError("TODO:")
