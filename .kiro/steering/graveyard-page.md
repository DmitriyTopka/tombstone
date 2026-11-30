---
inclusion: fileMatch
fileMatchPattern: "{src/tombstone/tombstones.py,docs/**}"
---

# Graveyard page rules

- The graveyard is one static HTML file with inline CSS and JS. No libraries, no CDN, no fonts from the network.
- No network calls: the page makes no request of its own (no fetch, XMLHttpRequest, sendBeacon, WebSocket or new Image).
- Size cap: the page stays one file under 1.5 MB.
- The page works without JavaScript, with a `noscript` fallback.
- Check the layout at 375 px and 1440 px wide.
- Respect reduced motion (`prefers-reduced-motion`).
- Every number shown to a human says whether it is `est.` or `actual`.
- Head tags for the link preview are static text, and their values are HTML-escaped.
