# Public demo hosting

The shareable demo is the single-file offline export:

- `dist/index.html` (same bytes as `app/export/redraft-lab-2020-demo.html`)

Rebuild before publishing:

```bash
python3 tools/quality_gate.py
```

GitHub Pages CI runs the same quality gate on `main` before uploading `_site/` from the rebuilt `dist/index.html`. Marker-only smoke checks are not enough to deploy.

## Fastest resume link (recommended)

### GitHub Pages

1. Create a public GitHub repo (example name: `redraft-lab-2020`).
2. Push this project with generated cache/landscape/`dist` kept current via `tools/quality_gate.py`.
3. Settings → Pages → source: GitHub Actions (workflow: Deploy GitHub Pages).
4. Resume URL looks like:

`https://YOUR_USERNAME.github.io/redraft-lab-2020/`

### Netlify Drop (no git required)

1. Open [https://app.netlify.com/drop](https://app.netlify.com/drop)
2. Drag the `dist/` folder
3. Use the generated `*.netlify.app` URL on your resume

## What employers should click

Open **Interesting Scenarios**, load a Famous fork (“Ball to Minnesota”, “Warriors skip Wiseman”, or “Later stars go Top 3”), use **Chaos** for a curated butterfly-effect rewrite, or paste a shared `?s=` scenario link. Then skim the Quick Verdict, receipts, and 5-year timeline story.

## Shareable scenario URLs

Completed timelines use a query parameter, not a hash and not a server route:

`https://YOUR_USERNAME.github.io/redraft-lab-2020/?s=lamelo-ball.anthony-edwards.james-wiseman`

The token is the three stable player ids in pick order. Query parameters keep GitHub Pages subdirectory hosting and hard refresh working without a router, and they do not collide with in-page section hashes. Reset clears the `s` parameter. Invalid tokens return to the normal entry state.
