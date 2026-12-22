# Fetch messages
<!-- agent-hint
covers: the EmailClient methods, the message dictionary and what happens to the read flags
source: mail_monitor/__init__.py:EmailClient
generated: no
verify: python3 -c 'import re,sys;t=open("docs/fetch.md").read();b=re.findall("```python\n(.*?)```",t,re.S);[compile(c,"docs/fetch.md","exec") for c in b];[exec(l) for c in b for l in re.findall("^(?:from [a-z_.]+ import [^(\n]+|import [a-z_., ]+)$",c,re.M)];sys.exit(not b)'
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
