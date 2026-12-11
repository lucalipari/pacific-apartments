import argparse
import hashlib
import json
import os
import re
import subprocess
import time
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit, quote

HOST = "pacific-apartments.it"
ROOT = "https://" + HOST
KEY = "2dcb2825966cb4a42d71ee8b75ef2e0b"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}

def git(*args):
    return subprocess.check_output(["git", *args])

def urls(data):
    result = {e.text.strip() for e in ET.fromstring(data).findall("s:url/s:loc", NS)}
    for url in result:
        p = urlsplit(url)
        if p.scheme != "https" or p.netloc != HOST or p.query or p.fragment:
            raise ValueError("Invalid sitemap URL: " + url)
    return result

def page(url):
    return urlsplit(url).path.lstrip("/") + "index.html" if url.endswith("/") else urlsplit(url).path.lstrip("/")

def select(old, new, changed):
    public = [p for p in changed if not p.startswith((".github/", "scripts/")) and p not in {"README.md", "INDEXNOW.md", KEY+".txt"}]
    pages = {page(u) for u in old | new}
    shared = any(p not in pages and p != "sitemap.xml" for p in public)
    return (old ^ new) | {u for u in new if shared or page(u) in public}

def request(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent":"Pacific-IndexNow/1.0", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()

def verify(commit, current, removed):
    token = os.environ["NETLIFY_AUTH_TOKEN"]
    site = os.environ["NETLIFY_SITE_ID"]
    endpoint = "https://api.netlify.com/api/v1/sites/" + quote(site, safe="")
    for attempt in range(30):
        status, body = request(endpoint, headers={"Authorization":"Bearer "+token})
        if status in (401,403,404):
            raise RuntimeError("Netlify configuration or authorization error: "+str(status))
        if status == 200:
            deploy = json.loads(body).get("published_deploy") or {}
            if deploy.get("state") == "ready" and deploy.get("commit_ref") == commit:
                checks = [(ROOT+"/sitemap.xml", Path("sitemap.xml").read_bytes()), (ROOT+"/"+KEY+".txt", Path(KEY+".txt").read_bytes())]
                checks += [(u, Path(page(u)).read_bytes()) for u in sorted(current)]
                if all(request(u, headers={"Cache-Control":"no-cache"}) == (200, expected) for u, expected in checks) and all(request(u)[0] in (404,410) for u in removed):
                    return
        if attempt < 29:
            time.sleep(20)
    raise RuntimeError("Exact production deploy not confirmed; no submission")

def submit(targets):
    payload = json.dumps({"host":HOST,"key":KEY,"keyLocation":ROOT+"/"+KEY+".txt","urlList":sorted(targets)}).encode()
    for attempt in range(3):
        try:
            status, _ = request("https://api.indexnow.org/indexnow", payload, {"Content-Type":"application/json; charset=utf-8"})
        except (OSError, TimeoutError):
            status = 503
        print("IndexNow HTTP", status)
        if status in (200,202):
            return
        if status == 429:
            raise RuntimeError("Rate limited; retry manually later")
        if status not in (500,502,503,504) or attempt == 2:
            raise RuntimeError("IndexNow failed: "+str(status))
        time.sleep(30 * (attempt+1))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="")
    parser.add_argument("--send", action="store_true")
    args = parser.parse_args()
    current = urls(Path("sitemap.xml").read_bytes())
    if Path(KEY+".txt").read_text().strip() != KEY:
        raise ValueError("Key mismatch")
    if args.base and re.fullmatch(r"[0-9a-f]{40}", args.base) and args.base != "0"*40:
        old = urls(git("show", args.base+":sitemap.xml"))
        changed = git("diff","--name-only","--no-renames","-z",args.base,"HEAD").decode().split("\0")
        targets = select(old,current,[p for p in changed if p])
    else:
        old = set()
        targets = current
    print("Selected:", sorted(targets))
    if args.send and targets:
        verify(git("rev-parse","HEAD").decode().strip(),current,old-current)
        submit(targets)
    else:
        print("No network submission")

if __name__ == "__main__":
    main()
