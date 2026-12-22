# Fetch messages
<!-- agent-hint
covers: the EmailClient methods, the message dictionary and what happens to the read flags
source: mail_monitor/__init__.py:EmailClient
generated: no
verify: python3 -c 'import re,sys,io,os,contextlib,inspect,imaplib,unittest.mock as m;t=open("docs/fetch.md").read();c,o=re.findall("```python\n(.*?)```.*?```text\n(.*?)```",t,re.S)[0];M=m.MagicMock();M.search.return_value=("OK",[b"1"]);M.fetch.return_value=("OK",[(b"1",b"Received: by mx.example.com;\n Mon, 1 Jan 2024 10:00:00 +0000\nFrom: Reports <reports@example.com>\nSubject: Build passed\n\n0 errors\n")]);imaplib.IMAP4_SSL=lambda *a,**k:M;os.environ.update(MAIL_USER="u",MAIL_PASSWORD="p");import mail_monitor;g={};mail_monitor.sleep=lambda s:g["monitor"].stop();f=io.StringIO();r=contextlib.redirect_stdout(f);r.__enter__();exec(c,g);r.__exit__(None,None,None);d={n:p.default for n,p in inspect.signature(mail_monitor.EmailClient).parameters.items()};sys.exit(f.getvalue()!=o or any(list(inspect.signature(getattr(mail_monitor.EmailClient,n)).parameters)[1:]!=[x for x in a.split(", ") if x] for n,a in re.findall(r"^\| `(\w+)\((.*?)\)` \|",t,re.M)))'
see: watch.md
-->

`EmailClient` reads a mailbox one time and returns a list of message dictionaries.

## Example

This example needs an IMAP account.

```python
import os
from mail_monitor import EmailClient

client = EmailClient(os.environ["MAIL_USER"], os.environ["MAIL_PASSWORD"],
                     address="imap.example.com")
for message in client.list_new_emails(whitelist=["reports@example.com"]):
    print(message["subject"])
```

For one unread message with the subject `Build passed`, the output is:

```text
Build passed
```

The connection uses SSL, but the library does not check the server certificate. See
[security](watch.md#security).

## Methods

| Method | Search filter | Delivered messages |
| :--- | :--- | :--- |
| `list_emails(whitelist, mark_as_seen, search_filter)` | `(ALL)` by default | Read if `mark_as_seen` is `True`, else unread. |
| `list_new_emails(whitelist, mark_as_seen)` | `(UNSEEN)` | Read if `mark_as_seen` is `True`, else unread. |
| `list_old_emails(whitelist)` | `(SEEN)` | **Unread.** |
| `mark_all_read()` | `(UNSEEN)` | Read. |

`mark_as_seen` is `False` by default. `EmailClient.send` raises `NotImplementedError`.

## Read flags

The library changes the `\Seen` flag on the server.

- With `mark_as_seen=False`, the library removes `\Seen` from each message that it returns.
  Thus `list_old_emails()` marks your read messages as unread.
- The library does not restore the flag of a message that the whitelist skips. The fetch command that the
  library uses (`RFC822`) sets `\Seen` on a standard IMAP server, so a skipped message becomes read.
- `mark_all_read()` downloads each unread message.

## Message fields

| Key | Content |
| :--- | :--- |
| `sender` | The name from the `From` header, or the address when the header has no `<...>` part. |
| `email` | The sender address. |
| `subject` | The raw `Subject` header. Encoded words such as `=?utf-8?q?...?=` stay encoded. A missing header gives the text `None`. |
| `payload` | The body as text. The `text/plain` part has priority. The library removes the markup from an HTML body. |
| `ts` | A Unix timestamp from the date in the `Received` header. The library ignores the time zone of that date. |

## Messages that stop a read

The library takes the date from the last line of the first `Received` header.
A read raises an error, and returns no message, in these conditions:

- A message has no `Received` header (`AttributeError`).
- The last line of that header holds more than the date, for example a header on one line (`TypeError`).

---
[← Prev](watch.md) · [Home](index.md)
