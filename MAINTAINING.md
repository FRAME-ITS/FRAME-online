# Maintaining FRAME Online

How the website is built and published, and what the maintainers do for content changes,
for the model pages and for a new FRAME release.

## 1. How the website is built

| Part | Where |
|---|---|
| Website pages (Markdown) | `docs/` |
| Configuration, menu (`nav`) | `mkdocs.yml` (MkDocs Material + macros plugin) |
| Styles, scripts | `docs/assets/css/frame.css`, `docs/assets/js/model-nav.js` |
| Model pages generator | `tools/model_pages.py` |
| Diagram images from EA | `tools/diagrams_from_ea_html.py` |
| Local preview with the model pages | `tools/preview_model_pages.ps1` |
| Build and publication | `.github/workflows/ci.yml` |

**CI** (GitHub Actions, `ci.yml`) runs on every push to `main` (i.e. when a pull request is merged) and
can be started by hand (*Actions → ci → Run workflow*). It:

1. downloads the FRAME model (`.qea`) and the zip of diagram images from the FRAME release named in `ci.yml`,
2. generates the model pages into `docs/model/5.3/` and puts the model tree into the menu,
3. builds the site with MkDocs and publishes it to the branch `gh-pages` (GitHub Pages):
   https://frame-online.eu/ (custom domain: the file `docs/CNAME` and the DNS records described in section "Domain"
   below; the old address https://frame-its.github.io/FRAME-online/ redirects there)

One run takes about 3–5 minutes. GitHub Actions on standard runners are free for public repositories,
so the builds use no credits. The generated pages are **never committed** (`docs/model/5.3/` is in `.gitignore`).

Pushes to other branches do not build or publish anything.

## 2. Changing website content

1. Create a branch, edit the Markdown in `docs/` (and `mkdocs.yml` for the menu).
2. Preview locally (section 5).
3. Push the branch, open a pull request, merge it. CI publishes the site.

## 3. The model pages

`tools/model_pages.py` reads the Enterprise Architect model file directly (a `.qea` file is an SQLite database,
so no EA is needed in CI) and writes one page per element:

| Element | Address (example) | Page |
|---|---|---|
| Model start page | `model/5.3/` | DFD0, Functional Areas, link to Terminators |
| Functional Area, High-Level Function | `functions/f3/1/1/` | name, its DFD, description, sub-functions, data stores, data flows of the DFD |
| Low-Level Function | `functions/f3/1/1/14/` | name, description, input and output data flows, User Needs served |
| Data flow | `data-flows/<name>/` | from → to, content, high-level flow |
| Data store | `data-stores/<name>/` | description, data received and provided |
| Terminators | `terminators/` | FRAME Context Diagram, top-level terminators |
| Terminator | `terminators/esp/b/` (mnemonic esp.b) | (top level: terminator diagram), description, sub-terminators, data flows |
| User Need group / topic / need | `user-needs/7/`, `user-needs/7/1/2/`, `user-needs/7/1/2/1/` | description, topics, user needs, functions serving it |

The addresses follow the hierarchy (FRAME number, User Need number, terminator mnemonic): removing the last
part of an address leads to the level above. Keep them stable — other sites and documents link to them.

**Left menu.** The generator puts the tree of functions, terminators and User Needs into the menu
(`--nav mkdocs.yml`, in CI only; `mkdocs.yml` in the repository keeps the single entry
`"FRAME 5.3 model (preview)": model/5.3/index.md`, which is replaced). `model-nav.js` hides the lowest level
(Low-Level Functions, sub-terminators, single User Needs) except the page that is open; they are reached from
the tables on the pages.

**Settings in `ci.yml`:**

| Variable | Meaning |
|---|---|
| `FRAME_MODEL_URL` | `.qea` file the pages are generated from (release asset) |
| `FRAME_DIAGRAMS_URL` | zip of the diagram images (release asset); empty = pages without images |
| `FRAME_MODEL_VERSION` | version shown on the pages, e.g. `5.3 (preview)`, `5.3` |
| `FRAME_MODEL_AREAS` | e.g. `F3` to generate one Functional Area only; empty = all |

Use release assets, not the `.qea` in the FRAME repository: that file is in Git LFS, and every build would
use the organisation's LFS bandwidth (1 GB/month free); release assets have no such limit.

Texts on the model pages come from the model. A wrong text is fixed in the model (FRAME repository),
not on the website.

## 4. Updating the model or the diagrams

The images of the diagrams can only be drawn by Enterprise Architect, so they are exported by hand once per
model version, then CI uses them.

### 4.1 Export the diagrams from EA

1. Open a **copy** of the model `.qea` in Enterprise Architect (never the file in the repository).
2. Select the package **Frame Repository** in the Browser.
3. *Publish → HTML → Standard HTML Report*: output to an empty folder, image format **PNG**,
   image quality **High Resolution** → *Generate* (a few minutes).
4. Make the zip (names the images by diagram GUID, reduces them to 256 colours, checks completeness):

   ```
   pip install pillow          (once; without Pillow the images are not reduced)
   python tools\diagrams_from_ea_html.py <HTML report folder> FRAME_<version>_diagrams.zip --model <model.qea>
   ```

   The output must say `0 diagrams without image`.

### 4.2 Check locally (section 5) with the new files

```
.\tools\preview_model_pages.ps1 -Model <model.qea> -Zip FRAME_<version>_diagrams.zip
```

### 4.3 Upload and publish

Replace the assets of the release named in `ci.yml` (here `5.3-preview` in FRAME-ITS/FRAME):

```
gh release upload 5.3-preview -R FRAME-ITS/FRAME --clobber FRAME_5.3_preview.qea FRAME_5.3_diagrams.zip
```

(or on GitHub: *Releases → edit → delete the old file → attach the new one*, same file name).
Then start CI by hand (*Actions → ci → Run workflow*), because nothing was pushed to `main`.

## 5. Local preview

Windows PowerShell, from the repository root:

```
.\tools\preview_model_pages.ps1              # all Functional Areas, files from the URLs in ci.yml
.\tools\preview_model_pages.ps1 -Areas F3    # one area only (much faster)
```

Open http://127.0.0.1:8000/ when the console shows *Serving on*. The first build of all areas
takes several minutes on Windows (about 3,400 model pages); the long list of pages "not included in the nav"
before it is only information. Ctrl+C stops the server.

Website content without the model pages: `mkdocs serve` (see README).

## 6. A new FRAME release (e.g. 5.3)

1. In FRAME-ITS/FRAME, create the release (tag `5.3`) and attach the model `.qea` and the diagrams zip
   (section 4.1), e.g. `FRAME_5.3.qea`, `FRAME_5.3_diagrams.zip`.
2. In `ci.yml`: `FRAME_MODEL_URL` and `FRAME_DIAGRAMS_URL` → the new assets, `FRAME_MODEL_VERSION: "5.3"`.
3. In `mkdocs.yml`: rename the menu entry `"FRAME 5.3 model (preview)"` (keep the path `model/5.3/index.md`);
   update the note in `docs/model/browse-online.md`.
4. Pull request → merge → check the site. The pre-release `5.3-preview` can then be deleted.

For a later version (e.g. 5.4) with its own pages next to 5.3: the folder `docs/model/5.3` is fixed in
`ci.yml`, `.gitignore`, `mkdocs.yml` and `browse-online.md`; generating two versions needs a second generation
step in `ci.yml` with its own URLs and folder.

## 7. Troubleshooting

| Problem | Cause / fix |
|---|---|
| CI fails at `curl` | A URL in `ci.yml` points to a release asset that does not exist (renamed or deleted). |
| Pages without images | `FRAME_DIAGRAMS_URL` empty, or the zip is from another model version (GUIDs differ) — export again (4.1). |
| A function or terminator is missing in the menu | It is not linked in the model: functions by «component of» to their parent, terminators need a mnemonic (Alias). |
| Old content after merging | CI still running or failed: see the *Actions* tab; the browser may also show a cached page. |
| `preview_model_pages.ps1` stops with a Python error | Run `python -m pip install --user mkdocs-material mkdocs-macros-plugin` and try again. |

## Domain frame-online.eu

GitHub Pages serves the site under the domain because of `docs/CNAME` (MkDocs copies it into every deploy;
without it `mkdocs gh-deploy --force` would drop the domain). DNS of frame-online.eu:

| Name | Type | Value |
|---|---|---|
| frame-online.eu | A | 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153 |
| frame-online.eu | AAAA | 2606:50c0:8000::153, 2606:50c0:8001::153, 2606:50c0:8002::153, 2606:50c0:8003::153 |
| www.frame-online.eu | CNAME | frame-its.github.io |
| _github-pages-challenge-FRAME-ITS.frame-online.eu | TXT | code from the organisation settings (domain verification) |

The MX records (mail for contact@frame-online.eu) are not touched. Repository Settings → Pages: custom domain
`frame-online.eu`, *Enforce HTTPS*.
