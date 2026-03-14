# Contributing to Apig

Welcome! This project welcomes contributions.

## Getting Started

1. Clone the repository
2. Install dependencies: `pip install -e .`
3. Run tests: `pytest`

## Code Style

- Follow PEP 8
- Use type hints where possible
- Use isort for import organization

## Submitting Changes

1. Create a feature branch
2. Make your changes
3. Submit a pull request

## Project Structure

```
apig/
├── apig/              # Main package
│   ├── apig.py        # Core API
│   ├── apig_enhanced.py
│   └── pigspawn.py
├── cmds/              # CLI commands
│   ├── runBlockchainAPI.py
│   └── runMarketAPI.py
├── test/              # Tests
└── cli.py             # CLI entry point
```

## License

By contributing, you agree that your contributions will be licensed under the project's LICENSE.
