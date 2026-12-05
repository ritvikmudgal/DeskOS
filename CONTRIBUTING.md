# Contributing

Contributions are welcome. Open an issue for a substantial change before starting implementation. Keep operating-system integrations behind `deskos/system`, keep gesture timing logic platform-independent, and add tests for behavior changes.

Development setup:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
```

Use clear type hints and logging, avoid collecting audio or telemetry, and describe macOS permission needs in documentation. Changes to gesture mappings should preserve the documented defaults unless a bug fix requires otherwise.
