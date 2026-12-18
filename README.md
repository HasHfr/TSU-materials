# TSU Materials

Study notes published with GitHub Pages: **https://hashfr.github.io/TSU-materials/**

## Adding a note

1. Save the HTML file in a subject folder under `notes/`, e.g. `notes/calculus/limits.html`.
   The folder name becomes the subject heading on the home page.
2. Make sure the file has a `<title>`. A `<meta name="description" content="…">` adds a summary line.
3. Commit and push:

   ```bash
   git add notes
   git commit -m "Add limits note"
   git push
   ```

About a minute later the note is live and listed on the home page. Share its link:
`https://hashfr.github.io/TSU-materials/notes/calculus/limits.html`

The home page list (`notes.json`) is generated automatically on every push, so you never edit `index.html` by hand.

## Previewing locally

```bash
python3 scripts/build_index.py
python3 -m http.server 8000
```

Then open http://localhost:8000.

> The site is public: anyone can read everything in this repository.
