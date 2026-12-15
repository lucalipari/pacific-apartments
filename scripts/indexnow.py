import argparse
from http.client import IncompleteRead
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
    env = os.environ.copy()
    env.pop("NETLIFY_AUTH_TOKEN", None)
    return subprocess.check_output(["git", *args], env=env)


def urls(data):
    result = {e.text.strip() for e in ET.fromstring(data).findall("s:url/s:loc", NS)}
    if not result:
        raise ValueError("Empty or unsupported sitemap")
    for url in result:
        p = urlsplit(url)
        if (
            p.scheme != "https"
            or p.netloc != HOST
            or p.query
            or p.fragment
            or not re.fullmatch(
                r"/(?:[a-zA-Z0-9_-]+/)*(?:[a-zA-Z0-9_-]+[.]html)?", p.path
            )
        ):
            raise ValueError("Invalid sitemap URL: " + url)
    return result


def page(url):
    return (
        urlsplit(url).path.lstrip("/") + "index.html"
        if url.endswith("/")
        else urlsplit(url).path.lstrip("/")
    )


def select(old, new, changed):
    public = [
        p
        for p in changed
        if not p.startswith((".github/", "scripts/"))
        and p not in {"README.md", "INDEXNOW.md", KEY + ".txt"}
    ]
    pages = {page(u) for u in old | new}
    shared = any(p not in pages and p != "sitemap.xml" for p in public)
    return (old ^ new) | {u for u in new if shared or page(u) in public}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request(url, data=None, headers=None):
    req = urllib.request.Request(
        url,
        data=data,
        headers={"User-Agent": "Pacific-IndexNow/1.0", **(headers or {})},
    )
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=25) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        with e:
            return e.code, b""


def probe(url, headers=None):
    try:
        return request(url, headers=headers)
    except (OSError, IncompleteRead):
        return 503, b""


# Netlify Forms rewrites only this opening tag at build time.
SOURCE_FORM = b'<form id="request" class="booking-panel booking-request" aria-labelledby="request-title" aria-describedby="request-privacy" method="POST" action="/" name="richiesta-informazioni" data-netlify="true" netlify-honeypot="bot-field">'
PUBLISHED_FORM = b"<form action='/' aria-describedby='request-privacy' aria-labelledby='request-title' class='booking-panel booking-request' id='request' method='POST' name='richiesta-informazioni'>"


def matches_public(url, expected, is_page):
    status, actual = probe(url, headers={"Cache-Control": "no-cache"})
    if status != 200:
        return False
    if actual == expected:
        return True
    return (
        is_page
        and expected.count(SOURCE_FORM) == 1
        and actual == expected.replace(SOURCE_FORM, PUBLISHED_FORM)
    )


def verify(commit, current, removed):
    token = os.environ.pop("NETLIFY_AUTH_TOKEN", "").strip()
    site = os.environ.get("NETLIFY_SITE_ID", "").strip()
    if (
        not token.isascii()
        or not token.isprintable()
        or not token
        or not re.fullmatch(r"[a-zA-Z0-9_-]+", site)
    ):
        raise RuntimeError("Missing or invalid Netlify configuration")
    endpoint = "https://api.netlify.com/api/v1/sites/" + quote(site, safe="")
    for attempt in range(30):
        status, body = probe(endpoint, headers={"Authorization": "Bearer " + token})
        if status != 200 and status not in (408, 429) and not 500 <= status < 600:
            raise RuntimeError(
                "Netlify configuration or authorization error: " + str(status)
            )
        if status == 200:
            try:
                deploy = json.loads(body).get("published_deploy") or {}
            except (ValueError, AttributeError):
                deploy = {}
            if (
                isinstance(deploy, dict)
                and deploy.get("state") == "ready"
                and deploy.get("commit_ref") == commit
            ):
                checks = [
                    (ROOT + "/sitemap.xml", Path("sitemap.xml").read_bytes()),
                    (ROOT + "/" + KEY + ".txt", Path(KEY + ".txt").read_bytes()),
                ]
                checks += [(u, Path(page(u)).read_bytes()) for u in sorted(current)]
                if all(
                    matches_public(u, expected, u in current) for u, expected in checks
                ) and all(
                    probe(u, headers={"Cache-Control": "no-cache"})[0] in (404, 410)
                    for u in removed
                ):
                    return
        if attempt < 29:
            time.sleep(20)
    raise RuntimeError("Exact production deploy not confirmed; no submission")


def submit(targets):
    payload = json.dumps(
        {
            "host": HOST,
            "key": KEY,
            "keyLocation": ROOT + "/" + KEY + ".txt",
            "urlList": sorted(targets),
        }
    ).encode()
    for attempt in range(3):
        try:
            status, _ = request(
                "https://api.indexnow.org/indexnow",
                payload,
                {"Content-Type": "application/json; charset=utf-8"},
            )
        except (OSError, IncompleteRead):
            status = 503
        print("IndexNow HTTP", status)
        if status in (200, 202):
            return
        if status == 429:
            raise RuntimeError("Rate limited; retry manually later")
        if status not in (500, 502, 503, 504) or attempt == 2:
            raise RuntimeError("IndexNow failed: " + str(status))
        time.sleep(30 * (attempt + 1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="")
    parser.add_argument("--send", action="store_true")
    args = parser.parse_args()
    current = urls(Path("sitemap.xml").read_bytes())
    if Path(KEY + ".txt").read_text().strip() != KEY:
        raise ValueError("Key mismatch")
    if args.base and args.base != "0" * 40:
        if not re.fullmatch(r"[0-9a-f]{40}", args.base):
            parser.error("base must be a full lowercase commit SHA")
        git("merge-base", "--is-ancestor", args.base, "HEAD")
        old = urls(git("show", args.base + ":sitemap.xml"))
        changed = (
            git("diff", "--name-only", "--no-renames", "-z", args.base, "HEAD")
            .decode()
            .split("\0")
        )
        targets = select(old, current, [p for p in changed if p])
    else:
        old = set()
        targets = current
    print("Selected:", sorted(targets))
    if args.send and targets:
        verify(git("rev-parse", "HEAD").decode().strip(), current, old - current)
        submit(targets)
    else:
        print("No network submission")


if __name__ == "__main__":
    main()
