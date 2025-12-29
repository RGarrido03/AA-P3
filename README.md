# AA-P3

## Install dependencies

Instead of pip, this project uses [uv](https://docs.astral.sh/uv/) for dependency management, which is a modern, fast, and secure package manager for Python made in Rust. To install the dependencies, run:

```bash
uv sync
```

If you don't have uv, you can install it by following the instructions on [uv's website](https://docs.astral.sh/uv/getting-started/installation/).

## CLI usage

The CLI is based on typer, which means there are help commands for each command (use the `--help` flag).

Run any command with `uv run cli <command> --help`. Check the available commands with `uv run cli --help`.
