# CLI Documentation

## Purpose
Command-line interface for apig - Generic API Gateway framework.

## Usage
```bash
python -m apig [OPTIONS] COMMAND [ARGS]
```

## Global Options

| Option | Type | Description |
|--------|------|-------------|
| `--verbose`, `-v` | flag | Enable verbose output |

## Commands

### query
Query an API endpoint with optional service and endpoint parameters.

```bash
python -m apig query --service myservice --endpoint /api/users
```

| Option | Type | Description |
|--------|------|-------------|
| `--service`, `-s` | text | Service name to query |
| `--endpoint`, `-e` | text | API endpoint path |
| `--timeout`, `-t` | int | Request timeout (default: 30) |

### status
Check API Gateway status.

```bash
python -m apig status
```

## Arguments

### Global Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--verbose`, `-v` | flag | No | Enable verbose output |

### Command Arguments

Each command may have additional arguments. See individual command sections below.

```bash
# Check status
python -m apig status

# Query an API with verbose output
python -m apig -v query --service github --endpoint /users/octocat
```
