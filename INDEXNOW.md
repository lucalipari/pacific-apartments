# IndexNow Auto V2 — production automation

## Configuration

GitHub Settings > Secrets and variables > Actions:
- Secret NETLIFY_AUTH_TOKEN: existing Netlify access token; never commit it.
- Variable NETLIFY_SITE_ID: existing Netlify project ID.
- The production job uses the ephemeral GitHub Actions token with read-only
  contents/actions permissions to consult its own workflow history.
No additional service, token, personal access token or paid dependency is needed.

## Why V1 blocked on 30 December 2026

Netlify reported the exact main commit ready and published, and all six URLs
responded. The public sitemap and IndexNow key matched the repository byte for byte.
However, HTML served by Netlify differed in three narrowly identified ways:
1. Netlify Forms rewrote the request form's opening tag.
2. Netlify Pretty URLs changed the same-language privacy.html and cookies.html
   anchors to their absolute extensionless same-language paths.
3. Netlify appended its public HUD script, containing the site's own ID.

V2 accounts only for these exact observations. All other HTML bytes, including
text, headings, JSON-LD, scripts, Hostex, form attributes and links, must still
match. The HUD is tolerated only as one exact suffix matching the site ID;
an unrecognized change fails closed. Sitemap and key remain exact byte
comparisons. Removed URLs must return 404/410. Netlify must report the exact
published commit ready both before and after the public checks. No redirects,
arbitrary HTML normalization, relaxed status rules or fallback sends are allowed.

## Usage and safety

- Pushes on main automatically consider delivery after the production deploy.
- Run workflow manually with both send and verify_only disabled for offline tests
  and URL selection; this review job can also run on a branch without credentials.
- Enable verify_only, leave send disabled, and choose main to check the actual
  Netlify deployment and public pages without notifying IndexNow.
- Enable send, leave verify_only disabled, and choose main for a real production
  submission. The send job is guarded so it cannot run on another branch.
- If both controls are enabled, neither production job runs.
- The CLI supports python3 scripts/indexnow.py (offline), --verify-only
  (read-only checks), and --send --history (production workflow).
- The public checks log mismatched URL/HTTP status or byte lengths and distinguish
  API, revision and page failures without displaying tokens/body contents.
- Temporary deploy checks are bounded to 30 attempts with 20 seconds between
  attempts; repeated identical diagnostics are suppressed. GitHub history API
  errors stop the send. IndexNow 200/202 are accepted; 429 stops for later
  investigation; transient 5xx/network errors retry at most twice. No indexing
  or AI citation guarantee.

## Delivery history and recovery

The serialized production job records coverage via its successful named send
step. On the next run the workflow looks back at up to 100 completed runs of this
workflow on main, inspecting jobs/steps (including rerun attempts). Dry runs,
verify-only checks and failed delivery steps are not receipts. A successful
send step also remains a receipt if subsequent cleanup fails.
The latest receipt provides the base SHA. Changes across missed/superseded
pushes are included, and reruns with no changed public URLs do not resubmit.
A successful zero-target step represents coverage inherited from the earlier
receipt or an operator-provided confirmed initial coverage base.

On the first V2 run, if no receipt exists, all current sitemap URLs are sent
unless an operator explicitly supplies an older confirmed coverage SHA. A
manual initial base must be an ancestor with a valid sitemap, not an arbitrary
recent commit; use a known earlier coverage point to capture missed deletions.
Once a V2 receipt exists, it takes precedence over manual base input.
For today's migration there are six current sitemap URLs and no known removed
URL; the default full-sitemap bootstrap is appropriate.

History must be readable and complete within the bounded window if no receipt
is found. Rewritten history or an inaccessible/truncated history fails closed.
Keep Actions history available. If historical runs were manually deleted or
aged out, or an IndexNow response was accepted but GitHub lost the success
record, an initial submission/retry can repeat notifications. This is a
best-effort deduplication mechanism, not an exactly-once protocol. Do not
replay manually unless needed. A blank base cannot recover unknown deletions.
Shared public files conservatively notify all pages; unchanged workflow, scripts
and documentation do not.

## Test and release

- Offline: python3 -m unittest discover -s scripts -p test_indexnow.py
- Dry selection: python3 scripts/indexnow.py
- Review branch: indexnow-auto-v2; no merge or real submission before approval.
- Read-only live validation compared all six source pages against HTTP responses,
  and sitemap/key byte-for-byte, with the three V2 transformations. Unit tests
  simulate the Netlify and IndexNow API; they must never contact those endpoints.
- The first real workflow after approved release must still be checked in Actions
  for the correct deploy, selected URLs and actual IndexNow HTTP 200/202.
- Standard GitHub public repository hosted runners are generally free, subject
  to plan limits. The production job reads GitHub Actions history with the
  built-in token. No extra Netlify deploys, paid services or API subscriptions
  are intended for validation; production publishing consumes the normal plan
  resources. Netlify plan/API access depends on the account.
