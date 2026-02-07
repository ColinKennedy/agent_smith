`agent_smith` is a simple AI agent, just for testing.


## Setup
### The Base Package
TODO: Do that bit as well
```
pip install agent_smith
```

### External Dependencies
This AI agent uses `TODO: name` to do tool calls. To install it:

TODO Finish
```
ollama pull qwen3:14b
ollama pull rjmalagon/qwen3:14b-q8_0
```


## How To Run
```sh
python -m agent_smith
```

## How To Develop
### Initialization (Run Once Per-Terminal)
```sh
python -m venv .venv
source .venv/bin/activate
pip install -e .[development]
```

### Development Commands
```sh
make mypy
make pylint
make run-ruff
```
