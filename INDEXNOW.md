# IndexNow production automation

Before merging, configure GitHub repository Settings > Secrets and variables > Actions:
- Secret NETLIFY_AUTH_TOKEN: a Netlify access token, never commit it.
- Variable NETLIFY_SITE_ID: the Netlify project ID.

The workflow runs only on main. Push compares previous and current sitemap and changed paths; shared assets conservatively notify all pages. Manual workflow dispatch defaults to dry run; send=true with no base submits all current URLs. To recover missed deletions or failed runs, supply the last successfully notified commit as base. Concurrent pushes can supersede pending runs; review failed/skipped runs and recover manually. No automatic recurring requests.

The script requires Netlify published_deploy state ready and matching commit_ref, then exact public HTML, sitemap and key bytes and 404/410 for removed URLs. Only the exact observed Netlify Forms opening tag rewrite is also accepted for HTML. Other HTML transformations or unavailable API fields cause safe failure; investigate rather than bypass. HTTP 200/202 accepted, 429 stops, temporary server/network failures retry at most twice. No indexing guarantee.

Offline tests: python3 -m unittest discover -s scripts -p test_indexnow.py
Dry run: python3 scripts/indexnow.py
No real submission is needed for review. GitHub public repositories generally have free standard hosted runners, subject to current limits and policies; Netlify plan/API access must be checked in the account. No paid service is added. Do not merge before approval.

Recovery procedure (after approval and release only)
----------------------------------------------------
Identify the last main commit with confirmed coverage before the first missed push.
Use its full 40-character lowercase ancestor SHA as base and leave send disabled.
Review the selected URLs, including deletions. A blank base cannot recover deletions.
Once the intended main revision is published, repeat with the same base and send enabled.
Check the revision and HTTP result in Actions. Replays can duplicate notifications.
There is no persistent delivery cursor. A rewritten history requires investigation.

Dry runs skip Netlify and IndexNow. Production refuses redirects, retries temporary
deploy probe failures up to 30 total checks 20 seconds apart within the job timeout,
and stops on invalid configuration. Sitemap paths support directories and .html pages
with ASCII letters, digits, underscores and hyphens. Run the offline suite from the
repository root with Python 3.11+ (temporary Git history and mocked HTTP).
