# Cloud Result: v52-16

- status: **failed**
- finished: 2026-12-30T03:30:45+00:00
- duration: 0.07s
- files: 1

## Files
- `job.py` (10816 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-open-02/cloud-open-02/results/v52-16/job.py", line 199, in <module>
    SPEC = {"domain": "news_guardian", "category": "text", "base": "https://www.theguardian.com/world/rss", "kind": "xml_item", "path": "", "regex": "", "fields": {}, "queries": ["world"], "pages": 1, "cloud": true, "bot": false, "prefix": "", "opts": {}, "note": ""}
                                                                                                                                                                                                                  ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```