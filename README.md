# context-pack

Pack repositories into deterministic token-budgeted context bundles for coding agents and local LLMs.

![CI](https://github.com/piolpro/context-pack/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

`context-pack` selects relevant source files, skips generated/vendor noise and emits one reproducible Markdown or plain-text context bundle. It is designed for small local models where every token matters.

## Features

- Deterministic file ordering and output
- Token-budget enforcement with a transparent estimator
- Generated/vendor/build directory exclusion
- Per-file truncation and binary detection
- Machine-readable manifest

## Install

```bash
pip install .
```

For development, clone the repository and run it directly:

```bash
python -m pip install -e .
```

## Quick start

```bash
context-pack pack . --budget 12000 --output context.md --manifest context.json
```

## Test

```bash
python -m unittest discover -s tests -v
```

The core library uses only the Python standard library unless explicitly documented otherwise.

## License

MIT. See [LICENSE](LICENSE).
