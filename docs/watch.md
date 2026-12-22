# Watch a mailbox
<!-- agent-hint
covers: how to run EmailMonitor on an IMAP mailbox and what stops it
source: mail_monitor/__init__.py:EmailMonitor, example.py
generated: no
verify: python3 -c 'import re,sys;t=open("docs/watch.md").read();b=re.findall("```python\n(.*?)```",t,re.S);[compile(c,"docs/watch.md","exec") for c in b];[exec(l) for c in b for l in re.findall("^(?:from [a-z_.]+ import [^(\n]+|import [a-z_., ]+)$",c,re.M)];sys.exit(not b)'
see: fetch.md
-->

`EmailMonitor` is a thread that reads a mailbox at an interval and calls your function for each message.

## Example

This example needs an IMAP account.

```python
import os
from mail_monitor import EmailMonitor


def new_email(message):
    print(message["email"], message["subject"])
    print(message["payload"])


monitor = EmailMonitor(os.environ["MAIL_USER"], os.environ["MAIL_PASSWORD"],
                       address="imap.example.com", port=993,
                       time_between_checks=30)
monitor.on_new_email = new_email
monitor.start()
```

## Steps

1. Put the account name and the password in environment variables. Do not write them in the source.
2. Give the IMAP `address` and `port` of your provider. The connection always uses SSL.
3. Set `on_new_email` to a function that takes one [message dictionary](fetch.md#message-fields).
4. Call `monitor.start()`.
5. To stop, call `monitor.stop()`, then `monitor.join()`. The thread finishes its current wait first.

The defaults are for Gmail. Gmail needs IMAP access and an
[app password](https://myaccount.google.com/apppasswords).

## Options

| Option | Default | Effect |
| :--- | :--- | :--- |
| `mail`, `password` | required | The IMAP login. |
| `address` | `imap.gmail.com` | The IMAP server. |
| `port` | `993` | The IMAP SSL port. |
| `folder` | `inbox` | The folder to read. |
| `time_between_checks` | `30` | Seconds to wait between two reads. |
| `whitelist` | `None` | A list of sender addresses. The monitor skips all other senders. |
| `mark_as_seen` | `True` | Mark each delivered message as read. |
| `filter` | `(UNSEEN)` | The IMAP search filter. |

## Limits

- An error in a read or in your function stops the thread. The library does not retry.
- Some messages stop the read with an error. See [messages that stop a read](fetch.md#messages-that-stop-a-read).
- The thread is not a daemon, so it keeps the process alive until you call `stop()`.
- The library sets no network timeout.
- With `mark_as_seen=False`, the same unread message arrives again at each read.

---
[Home](index.md) · [Next →](fetch.md)
