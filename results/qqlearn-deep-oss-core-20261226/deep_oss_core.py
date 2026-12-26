#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deep READ-ONLY idea extraction from the 2 core open-source repos, on a disposable cloud runner.
No code execution of target repos, no QQ login, no credentials, no binary downloads.
"""
import json, os, re, shutil, subprocess, time
from pathlib import Path

BASE = Path("/tmp/qqgrp_learn_core")
BASE.mkdir(parents=True, exist_ok=True)
REPOS = ["x86begin-c/yunqiao-qq", "dengyie/web-qq"]
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".zip", ".rar", ".7z", ".exe", ".dll",
            ".so", ".mp4", ".pdf", ".woff", ".woff2", ".ttf", ".pyc", ".lock", ".min.js"}
PRIORITY = re.compile(r"join|group|answer|question|verify|captcha|risk|queue|login|search|api|"
                      r"config|prompt|client|bot|web|plugin|加群|搜群|答题|风控|问题|队列|说明|文档", re.I)
DESIGN = re.compile(r"加群|搜群|入群|答题|问题|风控|封号|限速|间隔|队列|后台|登录|扫码|token|cookie|"
                    r"验证码|打码|审核|同意|邀请|接口|协议|注入|hook|headless|dryRun|dry_run|"
                    r"join.?group|search.?group|set_group_add_request|TODO|注意|说明|原理|思路", re.I)
DEF_RE = re.compile(r"^\s*(?:async\s+)?(?:def|class|function|export\s+(?:async\s+)?function)\s+[\w$]+")
URL_RE = re.compile(r"https?://[^\s\"'`<>\]\)]{8,160}")
CFG_RE = re.compile(r"^\s*([A-Z][A-Z0-9_]{2,}|[a-z_][a-z0-9_]{2,})\s*[:=]\s*")

def run(cmd, cwd=None, timeout=90):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           timeout=timeout, errors="replace")
        return p.returncode, (p.stdout or "") + (("\n[stderr]\n" + p.stderr) if p.stderr else "")
    except Exception as e:
        return -1, f"[ERR {type(e).__name__}: {e}]"

def probe(full):
    name = full.split("/")[-1]
    dest = BASE / name
    rec = {"repo": full, "url": "https://github.com/" + full}
    rc, out = run(["curl", "-sSL", "--max-time", "20", "https://api.github.com/repos/" + full])
    try:
        m = json.loads(out)
        rec["github"] = {k: m.get(k) for k in ("description", "stargazers_count", "pushed_at",
                                               "created_at", "language", "archived", "topics")}
    except Exception:
        rec["github"] = {"rc": rc}
    if dest.exists():
        shutil.rmtree(dest, ignore_errors=True)
    rc, out = run(["git", "clone", "--depth", "8", "--filter=blob:none",
                   "https://github.com/" + full + ".git", str(dest)], timeout=180)
    rec["clone_rc"] = rc
    if rc != 0 or not dest.exists():
        rec["status"] = "clone_failed"
        return rec
    rc, log = run(["git", "log", "--oneline", "-8", "--date=short", "--format=%h %ad %s"], cwd=str(dest))
    rec["commit_log"] = (log or "").splitlines()[:8]
    files = []
    for p in dest.rglob("*"):
        if p.is_file() and ".git" not in p.parts:
            files.append(str(p.relative_to(dest)))
    rec["file_count"] = len(files)
    rec["tree"] = sorted(files)[:160]
    readmes = [f for f in files if re.match(r"^readme(\.|$|[-_.])", f, re.I) or "/readme" in f.lower()]
    rec["readme_files"] = {}
    for rf in readmes[:3]:
        try:
            rec["readme_files"][rf] = (dest / rf).read_text(encoding="utf-8", errors="replace")[:18000]
        except Exception:
            pass
    # Rank text files for design-intent reading
    ranked = []
    for rel in files:
        ext = Path(rel).suffix.lower()
        if ext in SKIP_EXT or rel in readmes:
            continue
        fp = dest / rel
        try:
            if fp.stat().st_size > 160000:
                continue
            txt = fp.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        score = (10 if PRIORITY.search(rel) else 0) + len(DESIGN.findall(txt))
        ranked.append((score, rel, txt))
    ranked.sort(key=lambda x: (-x[0], x[1]))
    extracts = []
    total_chars = 0
    for score, rel, txt in ranked[:60]:
        if total_chars > 130000:
            break
        lines = txt.splitlines()
        design_lines = [ln.strip()[:220] for ln in lines if DESIGN.search(ln)][:24]
        defs = [ln.strip()[:160] for ln in lines if DEF_RE.match(ln)][:30]
        urls = sorted(set(URL_RE.findall(txt)))[:15]
        cfgs = [ln.strip()[:160] for ln in lines[:250] if CFG_RE.match(ln)][:18]
        head = "\n".join(lines[:45])[:2200]
        item = {"path": rel, "score": score, "bytes": len(txt), "head": head,
                "design_lines": design_lines, "defs": defs, "urls": urls, "config_keys": cfgs}
        extracts.append(item)
        total_chars += len(head) + sum(len(x) for x in design_lines + defs + urls + cfgs)
    rec["extracts"] = extracts
    rec["extract_count"] = len(extracts)
    rec["status"] = "deep_extracted"
    return rec

def main():
    out = []
    for r in REPOS:
        print("DEEP", r, flush=True)
        try:
            out.append(probe(r))
        except Exception as e:
            out.append({"repo": r, "status": "error", "error": repr(e)})
    p = Path(os.environ.get("CLOUD_RESULT_DIR", ".")) / "deep_oss_core.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("DONE", p, p.stat().st_size, flush=True)

if __name__ == "__main__":
    main()
