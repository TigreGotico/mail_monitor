# mail_monitor
<!-- agent-hint
covers: what mail_monitor does, how to install it, and one offline example
source: mail_monitor/__init__.py, pyproject.toml
generated: no
verify: python3 -c 'import re,sys,subprocess;t=open("README.md").read();p=re.findall("```python\n(.*?)```\n\n```text\n(.*?)```",t,re.S);sys.exit(not p or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True).stdout!=o for c,o in p))'
see: docs/index.md
-->

`mail_monitor` reads an IMAP mailbox and calls your Python function for each message that it finds.
It uses only the Python standard library.

- `EmailClient` logs in to an IMAP server over SSL, without a certificate check, and returns a list of messages.
- `EmailMonitor` is a thread that asks `EmailClient` for messages at an interval.

> **The library does not check the server certificate.** It uses the default `imaplib` SSL context, which
> accepts every certificate and every host name. An active attacker on the network path can read your
> password and your mail. The library has no option that turns the check on. Use it only on a network path
> that you trust.

## Install

```bash
uv pip install --prerelease=allow mail_monitor
```

## Quickstart

This example needs no server. It shows how the library turns an HTML message into text.

```python
from email.message import EmailMessage
from mail_monitor import EmailClient, html_to_text

message = EmailMessage()
message.set_content("<h1>Report</h1><p>All <b>12</b> jobs passed.</p>", subtype="html")

print(EmailClient.get_body(message))
print(html_to_text("<div>a &amp; b</div><script>x()</script>"))
```

```text
Report
All 12 jobs passed.
a & b
```

To read a real mailbox, see [Watch a mailbox](docs/watch.md).

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Index](docs/index.md) | The reading order. |
| [Watch a mailbox](docs/watch.md) | A monitor thread, its options and its limits. |
| [Fetch messages](docs/fetch.md) | One-time reads, the message fields and the read flags. |

## License

[Apache-2.0](LICENSE).
