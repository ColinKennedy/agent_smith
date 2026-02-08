.PHONY: mypy

check-ruff:
	python -m ruff check python

main:
	python -m agent_smith

mypy:
	python -m mypy --strict python

pylint:
	python -m pylint python

run-ruff:
	python -m ruff check --fix python
	python -m ruff format python
