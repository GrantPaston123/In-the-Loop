# In the Loop

Serve with `python3 -m http.server 8080 -d site`. Python 3.11+, curl and system timezone data are required. Run `python3 collect.py` for new reports and `python3 validate.py` to check the newest edition. Run `python3 test.py http://127.0.0.1:8080` with Playwright and Chromium installed against a full edition. Set CHROME to override the browser executable.

Choose GitHub Actions as the Pages source. A push to main deploys the checked-in report. The daily workflow starts at 06:00 America/Chicago, subject to GitHub queuing. Use Actions → Daily briefing → Run workflow to collect on demand. Refresh reloads published data. Same-day reruns replace the day's file only if at least as many stories qualify. A missing category aborts publication. Failed runs leave the last deployment in place.

The first edition was edited by hand. Later editions use three selected publisher sentences and separate topic-based analysis prompts. Feed dates and headlines are checked against linked pages, without independent confirmation of underlying claims. News engagement uses Hacker News matches where present. Reddit uses public top posts when accessible, with ApeWisdom WallStreetBets activity as fallback. Tracker times indicate observation. Source pages and counts change. Rankings are estimates, not financial recommendations.
