# mail_monitor

A standard-library IMAP reader: `EmailClient` fetches messages, `EmailMonitor` polls in a thread.

## Map

- `mail_monitor/__init__.py`: all the code.
- `mail_monitor/version.py`: written by the release workflow. Do not edit it.
- `tests/test_email_client.py`: tests with a mocked IMAP connection.
- `example.py`: a script that needs a real account.
- `docs/`: user documentation, index in `docs/index.md`.

## Commands

```bash
uv venv && uv pip install --prerelease=allow -e '.[test]'
.venv/bin/pytest
```

## Rules

- The package has no runtime dependency.
- No test and no docs check connects to a mail server.
- Branch from `dev` and open the pull request to `dev`.
