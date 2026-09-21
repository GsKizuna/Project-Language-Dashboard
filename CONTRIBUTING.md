# Contributing

Thank you for your interest in Project Language Dashboard.

Project Language Dashboard is open-source software licensed under the
**Mozilla Public License 2.0 (MPL-2.0)**.

## Development setup

Create a virtual environment:

```bash
python -m venv .venv
```

Windows:

```bat
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
```

Linux / macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
```

Run the dashboard:

```bash
python app.py
```

Run tests:

```bash
python -m pytest
```

## Pull requests

Keep changes focused and easy to review.

When changing scanner behavior:

- add or update tests;
- document new extensions or asset types;
- preserve case-insensitive extension handling where appropriate.

When changing the interface:

- keep the external translation system in `lang/`;
- update every bundled language when adding user-visible strings;
- avoid placing language dictionaries directly in `static/app.js`.

Do not commit:

- virtual environments;
- SQLite databases;
- runtime logs;
- private project data;
- local Docker project mounts;
- secrets or credentials.

## License

Contributions accepted into this repository are made available under
**MPL-2.0**.

See [`LICENSE`](LICENSE) for the complete license text.
