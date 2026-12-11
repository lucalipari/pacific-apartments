# IndexNow production automation

Before merging, configure GitHub repository Settings > Secrets and variables > Actions:
- Secret NETLIFY_AUTH_TOKEN: a Netlify access token, never commit it.
- Variable NETLIFY_SITE_ID: the Netlify project ID.

The workflow runs only on main. Push compares previous and current sitemap and changed paths; shared assets conservatively notify all pages. Manual workflow dispatch defaults to dry run; send=true with no base submits all current URLs. To recover missed deletions or failed runs, supply the last successfully notified commit as base. Concurrent pushes can supersede pending runs; review failed/skipped runs and recover manually. No automatic recurring requests.

The script requires Netlify published_deploy state ready and matching commit_ref, then exact public HTML, sitemap and key bytes and 404/410 for removed URLs. Netlify HTML transformations or unavailable API fields cause safe failure; investigate rather than bypass. HTTP 200/202 accepted, 429 stops, temporary server/network failures retry at most twice. No indexing guarantee.

Offline tests: python3 -m unittest discover -s scripts -p test_indexnow.py
Dry run: python3 scripts/indexnow.py
No real submission is needed for review. GitHub public repositories generally have free standard hosted runners, subject to current limits and policies; Netlify plan/API access must be checked in the account. No paid service is added. Do not merge before approval.
