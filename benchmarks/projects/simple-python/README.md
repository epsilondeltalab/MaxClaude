# Simple Python Calculator

Minimal Python project for benchmarking scenarios S1, S2, S3, S4, S13.

## Setup

```bash
pip install -r requirements.txt
```

## Run Tests

```bash
pytest tests/ -v
```

## Intentional Issues

- `paginate()` function has off-by-one error (for S2 bug fix scenario)
- `process_data()` has complex nested logic (for S4 refactoring scenario)
- No logging (for S3 logging scenario)
- Missing `fibonacci()` function (for S1 add function scenario)
- Tests incomplete (for S13 comprehensive tests scenario)
