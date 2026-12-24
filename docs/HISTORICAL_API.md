# Historical API boundary

Official documentation: https://docs.stake.com/ (1.1.0).
Only the documented existing-bet preview operation is implemented. The POST method is a query, not placement. Active records are rejected. No wallet, rewards, tips, gifts or betting operations are enabled. The legacy Stake constructor remains disabled.

This standalone adapter is not wired into the offline Flask app. Credentials are read only from the server environment GORK_HISTORY_API_TOKEN; never commit them or use browser session cookies. No live authentication has been tested. Use only authorized historical data. Responses are reduced to completed-record accounting fields; identity fields are discarded. No automatic retry. A five-second request interval and five-minute cooldown after three failures are conservative local policies, not provider guarantees. Socket timeout is not an end-to-end deadline. Mock tests do not certify provider compatibility.

Dashboard integration: Settings > Historical API. Disabled by default; requires GORK_HISTORY_ENABLED=1 and an authorized token in the server secret environment. The worker receives only the token environment variable, not Flask secrets. The parent terminates and waits for the worker after a 12-second subprocess timeout (process creation overhead is outside this deadline). No live credentials tested. All worker failures are redacted and impose cooldown. Historical data is not added to synthetic research history.
