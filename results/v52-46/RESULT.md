# Cloud Result: v52-46

- status: **failed**
- finished: 2026-12-30T03:38:15+00:00
- duration: 0.06s
- files: 1

## Files
- `job.py` (10983 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-open-02/cloud-open-02/results/v52-46/job.py", line 199, in <module>
    SPEC = {"domain": "software_coolapk", "category": "software", "base": "https://api.coolapk.com/v6/search?keyword={q}&type=app", "kind": "json_path", "path": "data", "regex": {"id": "apkid", "title": "appname", "summary": "summary", "url": "apkid"}, "fields": {}, "queries": ["AI", "智能", "助手"], "pages": 2, "cloud": true, "bot": false, "prefix": "https://www.coolapk.com/apk/", "opts": {}, "note": "v51 403，云端重试"}
                                                                                                                                                                                                                                                                                                                                   ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```