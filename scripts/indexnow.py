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
    env.pop("GITHUB_TOKEN", None)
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


# Exact transformations observed on all six production pages, 2026-12-30.
SOURCE_FORM = b'<form id="request" class="booking-panel booking-request" aria-labelledby="request-title" aria-describedby="request-privacy" method="POST" action="/" name="richiesta-informazioni" data-netlify="true" netlify-honeypot="bot-field">'
PUBLISHED_FORM = b"<form action='/' aria-describedby='request-privacy' aria-labelledby='request-title' class='booking-panel booking-request' id='request' method='POST' name='richiesta-informazioni'>"


def equivalent_html(url, expected, actual, site):
    """Only allow the three observed Netlify transformations, not arbitrary HTML."""
    if expected == actual:
        return True
    path = urlsplit(url).path
    if not path.endswith("/"):
        return False
    if site:
        hud = (
            b'<script async src="/.netlify/scripts/hud?variant=public" '
            b'data-nf-variant="public" data-netlify-site-id="' + site.encode("ascii") +
            b'" data-app-host="app.netlify.com" data-account-tier="free"></script>\n'
        )
        if actual.endswith(hud) and actual.count(hud) == 1 and hud not in expected:
            actual = actual[:-len(hud)]
    if expected.count(SOURCE_FORM) == 1 and actual.count(PUBLISHED_FORM) == 1:
        actual = actual.replace(PUBLISHED_FORM, SOURCE_FORM, 1)
    for name in ("privacy", "cookies"):
        local = ('<a href="' + name + '.html">').encode()
        published = ("<a href='" + path + name + "'>").encode()
        if local in expected:
            actual = actual.replace(published, local)
    return actual == expected


def public_check(url, expected, is_page, site=""):
    status, actual = probe(url, headers={"Cache-Control": "no-cache"})
    if status != 200:
        return f"{url}: HTTP {status}"
    if actual == expected or (is_page and equivalent_html(url, expected, actual, site)):
        return None
    return f"{url}: content mismatch (expected {len(expected)} bytes, received {len(actual)})"


def matches_public(url, expected, is_page, site=""):
    return public_check(url, expected, is_page, site) is None


def deployment_status(endpoint, token, commit):
    status, body = probe(endpoint, headers={"Authorization": "Bearer " + token})
    if status != 200:
        if status not in (408, 429) and not 500 <= status < 600:
            raise RuntimeError("Netlify configuration or authorization error: " + str(status))
        return f"Netlify API HTTP {status}", None
    try:
        deploy = json.loads(body).get("published_deploy") or {}
    except (ValueError, AttributeError):
        deploy = {}
    if not isinstance(deploy, dict) or not deploy:
        return "Netlify API: missing published_deploy", None
    state = deploy.get("state")
    if state != "ready":
        return "Netlify API: published deploy is not ready", None
    if deploy.get("commit_ref") != commit:
        return "Netlify API: published commit does not match expected revision", None
    return None, deploy.get("id")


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
    checks = [
        (ROOT + "/sitemap.xml", Path("sitemap.xml").read_bytes()),
        (ROOT + "/" + KEY + ".txt", Path(KEY + ".txt").read_bytes()),
    ]
    checks += [(u, Path(page(u)).read_bytes()) for u in sorted(current)]
    previous = None
    for attempt in range(30):
        problem, deploy_id = deployment_status(endpoint, token, commit)
        if not problem:
            problems = [
                p for u, expected in checks
                if (p := public_check(u, expected, u in current, site))
            ]
            for u in sorted(removed):
                status, _ = probe(u, headers={"Cache-Control": "no-cache"})
                if status not in (404, 410):
                    problems.append(f"{u}: removed URL still returns HTTP {status}")
            if not problems:
                # A newer production deployment may have arrived during public checks.
                problem, last_id = deployment_status(endpoint, token, commit)
                if not problem and last_id == deploy_id:
                    print(f"Verified published commit {commit}: {len(current)} pages, sitemap and key; {len(removed)} removals")
                    return
                problems.append(problem or "Published deploy changed during verification")
            problem = "; ".join(problems)
        if problem != previous:
            print(f"Deploy verification attempt {attempt + 1}: {problem}", flush=True)
            previous = problem
        if attempt < 29:
            time.sleep(20)
    raise RuntimeError("Exact production deploy not confirmed; no submission: " + str(previous))


GITHUB_API = "https://api.github.com/repos/lucalipari/pacific-apartments"
RECEIPT_JOB = "notify-v2"
RECEIPT_STEP = "Send verified URLs and record coverage"


def github_json(path, token):
    status, body = probe(
        GITHUB_API + path,
        headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json"},
    )
    if status != 200:
        raise RuntimeError("Cannot read IndexNow delivery history: GitHub HTTP " + str(status))
    try:
        value = json.loads(body)
    except ValueError:
        raise RuntimeError("Invalid GitHub delivery history response") from None
    if not isinstance(value, dict):
        raise RuntimeError("Invalid GitHub delivery history response")
    return value


def successful_receipt(data):
    jobs = data.get("jobs")
    if not isinstance(jobs, list):
        raise RuntimeError("Invalid GitHub jobs response")
    if isinstance(data.get("total_count"), int) and data["total_count"] > len(jobs):
        raise RuntimeError("GitHub jobs history truncated; manual investigation required")
    return any(
        job.get("name") == RECEIPT_JOB
        and any(
            step.get("name") == RECEIPT_STEP and step.get("conclusion") == "success"
            for step in job.get("steps", [])
        )
        for job in jobs
    )


def delivery_base(head, initial):
    """Use last recorded coverage, including previous attempts of a rerun."""
    token = os.environ.pop("GITHUB_TOKEN", "").strip()
    run_id = os.environ.get("GITHUB_RUN_ID", "")
    attempt = os.environ.get("GITHUB_RUN_ATTEMPT", "1")
    if not token or not token.isascii() or not token.isprintable() or not run_id.isdigit() or not attempt.isdigit():
        raise RuntimeError("GitHub delivery history credentials unavailable")
    if int(attempt) > 1:
        data = github_json("/actions/runs/" + run_id + "/jobs?filter=all&per_page=100", token)
        if successful_receipt(data):
            print("This workflow already recorded coverage on an earlier attempt.")
            return head
    data = github_json("/actions/workflows/indexnow.yml/runs?branch=main&status=completed&per_page=100", token)
    runs = data.get("workflow_runs")
    if not isinstance(runs, list) or not isinstance(data.get("total_count"), int):
        raise RuntimeError("Invalid GitHub workflow history")
    for run in runs:
        rid, sha = str(run.get("id", "")), run.get("head_sha", "")
        if rid == run_id:
            continue
        if not rid.isdigit() or not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise RuntimeError("Invalid GitHub workflow run metadata")
        jobs = github_json("/actions/runs/" + rid + "/jobs?filter=all&per_page=100", token)
        if successful_receipt(jobs):
            # Reject rewritten history or a run of an older commit after newer coverage.
            try:
                git("merge-base", "--is-ancestor", sha, head)
            except subprocess.CalledProcessError:
                raise RuntimeError("Last recorded delivery is not an ancestor; manual investigation required") from None
            print("Last recorded coverage:", sha)
            return sha
    if data["total_count"] > len(runs):
        raise RuntimeError("Delivery history window exhausted; manual investigation required")
    print("No V2 delivery receipt found; using explicit initial base or all sitemap URLs.")
    return initial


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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--send", action="store_true")
    mode.add_argument("--verify-only", action="store_true")
    parser.add_argument("--history", action="store_true", help="Use GitHub Actions delivery receipts")
    args = parser.parse_args()
    if args.base and not re.fullmatch(r"[0-9a-f]{40}", args.base):
        parser.error("base must be a full lowercase commit SHA")
    if args.history and not args.send:
        parser.error("--history is only supported for production sends")
    current = urls(Path("sitemap.xml").read_bytes())
    if Path(KEY + ".txt").read_text().strip() != KEY:
        raise ValueError("Key mismatch")
    head = git("rev-parse", "HEAD").decode().strip() if (args.send or args.verify_only or args.base) else ""
    base = delivery_base(head, args.base) if args.history else args.base
    if base and base != "0" * 40:
        git("merge-base", "--is-ancestor", base, "HEAD")
        old = urls(git("show", base + ":sitemap.xml"))
        changed = (
            git("diff", "--name-only", "--no-renames", "-z", base, "HEAD")
            .decode()
            .split("\0")
        )
        targets = select(old, current, [p for p in changed if p])
    else:
        old = set()
        targets = current
    print("Selected:", sorted(targets), flush=True)
    if args.verify_only:
        verify(head, current, old - current)
        print("Verification only; no IndexNow submission")
    elif args.send and targets:
        verify(head, current, old - current)
        submit(targets)
    else:
        print("No network submission")


if __name__ == "__main__":
    main()
