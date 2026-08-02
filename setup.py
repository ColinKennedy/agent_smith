"""The main package definition for `agent_smith`."""

import pathlib
import setuptools


def _read_requirements() -> list[str]:
    output: list[str] = []
    requirements_path = pathlib.Path(__file__).parent / "requirements.txt"

    with requirements_path.open() as handler:
        for line in handler:
            line = line.strip()

            if line:
                output.append(line)

    return output


setuptools.setup(
    name="agent_smith",
    version="0.1.0",
    description="A simple AI agent.",
    python_requires=">=3.9",

    package_dir={"": "python"},
    packages=setuptools.find_packages(where="python"),

    install_requires=_read_requirements(),
    extras_require={
        "development": [
            "basedpyright>=1.37,<2",
            "pylint>=4.0,<5",
            "ruff>=0.15,<1",
        ],
    },
)
