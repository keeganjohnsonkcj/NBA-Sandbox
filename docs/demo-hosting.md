# Public demo hosting

The shareable demo is the single-file offline export:

- `dist/index.html` (same bytes as `app/export/redraft-lab-2020-demo.html`)

Rebuild before publishing:

```bash
python3 tools/quality_gate.py
# or just:
python3 app/export/build_demo_html.py
cp app/export/redraft-lab-2020-demo.html dist/index.html
```

## Fastest resume link (recommended)

### GitHub Pages

1. Create a public GitHub repo (example name: `redraft-lab-2020`).
2. Push this project (or at least `dist/index.html`).
3. Settings → Pages → Deploy from branch → `/dist` (or put `index.html` at repo root / `docs/`).
4. Resume URL looks like:

`https://YOUR_USERNAME.github.io/redraft-lab-2020/`

### Netlify Drop (no git required)

1. Open [https://app.netlify.com/drop](https://app.netlify.com/drop)
2. Drag the `dist/` folder
3. Use the generated `*.netlify.app` URL on your resume

## What employers should click

Lead with a famous fork on the page (“Ball to Minnesota”, “Warriors skip Wiseman”, or “Later stars go Top 3”), then skim the 5-year timeline story.
