#!/usr/bin/env python3
"""Read-only, zero-dependency HTTP readiness probe for AIVideoChat Omegle alternative pages."""
import json
import re
import sys
import urllib.error
import urllib.request

URLS = [
    "https://aivideochat.im/",
    "https://aivideochat.im/ai-omegle-alternative",
    "https://aivideochat.im/ai-video-chat",
    "https://aivideochat.im/ai-companions",
]
UA = "aivideochat-omegle-probe/1.0 (+https://github.com/tengbot/ai-omegle-alternative-browser-guide)"


def probe(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            x_robots = resp.headers.get("X-Robots-Tag", "")
            meta_noindex = bool(re.search(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', body, re.I))
            noindex = ("noindex" in x_robots.lower()) or meta_noindex
            title_m = re.search(r"<title>(.*?)</title>", body, re.I | re.S)
            title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else ""
            return {"url": url, "status": resp.status, "noindex": noindex, "x_robots": x_robots, "title": title, "ok": resp.status == 200 and not noindex}
    except urllib.error.HTTPError as e:
        return {"url": url, "status": e.code, "noindex": None, "error": str(e), "ok": False}
    except Exception as e:
        return {"url": url, "status": None, "noindex": None, "error": f"{type(e).__name__}: {e}", "ok": False}


def main() -> int:
    results = [probe(u) for u in URLS]
    if "--json" in sys.argv:
        print(json.dumps({"results": results, "all_ok": all(r["ok"] for r in results)}, indent=2))
    else:
        for r in results:
            tag = "OK" if r["ok"] else "FAIL"
            print(f"[{tag}] {r['status']} noindex={r['noindex']} {r['url']} — {r.get('title') or r.get('error', '')}")
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
