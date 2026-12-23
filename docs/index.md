# mail_monitor documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9_-]*\.md)' docs/index.md | tr -d '()' | sort -u) && python3 -c 'import re,sys,subprocess;t=open("docs/index.md").read();p=re.findall("```python\n(.*?)```\n\n```text\n(.*?)```",t,re.S);sys.exit(not p or any(subprocess.run([sys.executable,"-c",c],capture_output=True,text=True).stdout!=o for c,o in p))'
see: ../README.md
-->

`mail_monitor` calls your Python function for each message that it reads from an IMAP mailbox.

The package needs **no third-party dependency**.

## Quickstart

```bash
uv pip install --prerelease=allow mail_monitor
```

```python
from mail_monitor import html_to_text

print(html_to_text("<p>Build <b>passed</b></p><p>0 errors</p>"))
```

```text
Build passed
0 errors
```

## Pages

| Page | What you get there |
| :--- | :--- |
| [Watch a mailbox](watch.md) | A monitor thread, its options and its limits. |
| [Fetch messages](fetch.md) | One-time reads, the message fields and the read flags. |
