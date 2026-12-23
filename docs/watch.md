# Watch a mailbox
<!-- agent-hint
covers: how to run EmailMonitor on an IMAP mailbox and what stops it
source: mail_monitor/__init__.py:EmailMonitor, example.py
generated: no
verify: python3 -c 'import re,sys,io,os,contextlib,inspect,imaplib,unittest.mock as m;t=open("docs/watch.md").read();c,o=re.findall("```python\n(.*?)```.*?```text\n(.*?)```",t,re.S)[0];M=m.MagicMock();M.search.return_value=("OK",[b"1"]);M.fetch.return_value=("OK",[(b"1",b"Received: by mx.example.com;\n Mon, 1 Jan 2024 10:00:00 +0000\nFrom: Reports <reports@example.com>\nSubject: Build passed\n\n0 errors\n")]);imaplib.IMAP4_SSL=lambda *a,**k:M;os.environ.update(MAIL_USER="u",MAIL_PASSWORD="p");import mail_monitor;g={};mail_monitor.sleep=lambda s:g["monitor"].stop();f=io.StringIO();r=contextlib.redirect_stdout(f);r.__enter__();exec(c,g);g["monitor"].join();r.__exit__(None,None,None);d={n:p.default for n,p in inspect.signature(mail_monitor.EmailMonitor).parameters.items()};sys.exit(f.getvalue()!=o or any(str(d[n])!=v for n,v in re.findall(r"^\| `(\w+)` \| `(.*?)` \|",t,re.M)))'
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

For an unread message from `reports@example.com`, the function prints:

```text
reports@example.com Build passed
0 errors
```

## Steps

1. Put the account name and the password in environment variables. Do not write them in the source.
2. Give the IMAP `address` and `port` of your provider. The connection always uses SSL, and
   [the library checks the certificate](#security).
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
| `mark_as_seen` | `True` | Mark each message as read during the read, before `on_new_email` gets it. |
| `filter` | `(UNSEEN)` | The IMAP search filter. |
| `ssl_context` | `None` | An `ssl.SSLContext`. With `None`, the library makes one with `ssl.create_default_context()`. |

## Security

**The library checks the server certificate and its host name.** On a failed check it raises
`ssl.SSLCertVerificationError` before it sends the login. For a server with a self-signed certificate, give
`ssl_context=ssl.create_default_context(cafile="server.pem")`.

The library sends the account name and the password with the IMAP `LOGIN` command.

## Limits

- With `mark_as_seen=True`, an error in your function loses the message for the next read: the message is
  already marked as read, and the default filter returns unread messages only.
- An error in a read or in your function stops the thread. The library does not retry.
- Some messages stop the read with an error. See [messages that stop a read](fetch.md#messages-that-stop-a-read).
- The thread is not a daemon, so it keeps the process alive until you call `stop()`.
- The library sets no network timeout.
- With `mark_as_seen=False`, the same unread message arrives again at each read.

---
[Home](index.md) · [Next →](fetch.md)
