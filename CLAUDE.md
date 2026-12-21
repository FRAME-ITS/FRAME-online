# FRAME Online – notes for Claude

Handover for a Claude session that develops and maintains this website (state of 5 December 2026).
Read this first, then `MAINTAINING.md` (how the site and the model pages are built) and `README.md`.

## What this is

- **FRAME Online** (https://frame-online.eu/, published by GitHub Pages; the old address https://frame-its.github.io/FRAME-online/ redirects there; `docs/CNAME` keeps the domain on every deploy – do not delete it) is the website of FRAME, the European ITS Framework
  Architecture, maintained by the **FRAME Maintainers** (a group of organisations, decisions by the maintainers'
  processes – TCPs and decision requests, see the FRAME repository's CONTRIBUTING.md).
- The model, the tool (Enterprise Architect project) and the releases live in **FRAME-ITS/FRAME**; this repository is
  only the website.
- Site language: **English**. Audience (from the website review 2026-12 with three personas): a curious visitor who does
  not know what an ITS architecture is, a practitioner who wants to browse the architecture online, and an expert
  who wants to download the release and work in Enterprise Architect. Write for the first one on the entry pages
  (plain words, an example before the theory), keep exact terms on the model and release pages.

## How the site is built (short; details in MAINTAINING.md)

- MkDocs + Material for MkDocs + macros plugin. Configuration and menu: `mkdocs.yml`. Content: `docs/`.
- CI (`.github/workflows/ci.yml`) runs on push to `main` and by hand (*Run workflow*): downloads the FRAME model
  and the diagram zip from a FRAME release (URLs in `ci.yml`), generates the model pages with
  `tools/model_pages.py` into `docs/model/5.3/` (never committed), puts the model tree into the menu, builds,
  publishes to `gh-pages` with `mkdocs gh-deploy --force`. Free (public repository), about 3–5 minutes.
- Model pages = generated. **Do not edit `docs/model/5.3/`**; change the generator, `docs/assets/css/frame.css`
  (`.frame-model` tables) or `docs/assets/js/model-nav.js` (lighter left menu). Texts on model pages come from the
  model: fix them in FRAME-ITS/FRAME (tools/fixes/... scripts), not here.

## Working rules

1. **Branch → pull request → merge.** Never commit to `main`. One topic per branch, a short English commit message,
   a PR description that a maintainer can review in a minute (what changed, why, what to check).
2. **Preview before proposing:** `mkdocs build` must show no new WARNING for the pages you touched; with model pages
   `tools/preview_model_pages.ps1` (Windows) or the CI steps by hand. Look at changed pages in a browser
   (screenshots at desktop and phone width when layout changes).
3. **Keep addresses stable.** Pages are linked from documents and other sites; when a page moves, leave a short page
   at the old address with a link, or update every link. Model page addresses follow the model hierarchy
   (`functions/f3/1/1/14/`, `user-needs/7/1/2/1/`, `terminators/esp/b/`).
4. **Facts must agree across pages.** Release numbers and dates are kept in `docs/releases.md` (source of truth);
   `docs/index.md` (front matter `version:` = latest release, shown by `{{ page.meta.version }}`),
   `docs/model/frame-architecture-5.md`, `docs/getting-started/tool.md` and `docs/faq.md` must not contradict it.
   Dates are written DD.MM.YYYY in tables, "Month YYYY" in news.
5. **Licence** (decision FRAME-D3, December 2026): content CC BY 4.0 (`LICENSE`), code MIT (`LICENSE-CODE`),
   © AustriaTech on behalf of the FRAME Forum and contributors, releases 5.0 and later. Keep `about.md`, `credit.md`,
   the footer (`copyright:` in `mkdocs.yml`) and README consistent with it.
6. **Names of organisations / people** on the website only with their consent (open item: About page).
7. Do not reintroduce removed things without asking (e.g. the old WordPress pages, removed in December 2026;
   they are in the git history).

## Typical tasks

### Add a news item ("aktuality")

News is the list under `## News` in `docs/index.md`, **newest first**, one bullet each, at most ~5 items
(move older ones out, or into `releases.md` if they are about releases). Format:

```markdown
 - **December 2026** – FRAME 5.3 released: corrected relationships, toolbox V1.3 and the whole model browsable
   online. See [Release history](releases.md) and [Browse online](model/browse-online.md).
```

One or two sentences, a link to the details, no marketing words. If the news is a release, also update
`releases.md` and the front matter `version:` of `index.md`. If it is an event or a document, link the source.

### A new FRAME release (e.g. 5.3)

Follow MAINTAINING.md section 6 (release assets → `ci.yml` URLs and `FRAME_MODEL_VERSION` → menu title
"FRAME 5.3 model" → `browse-online.md` note), then `releases.md`, `index.md` (`version:` and a news item),
`frame-architecture-5.md`, `tool.md` (download links), and delete the pre-release `5.3-preview` when the site
works with the release files.

### Update the model pages after a model change

Diagram images come from an EA export (Publish → HTML → Standard HTML Report of *Frame Repository*, PNG, High
Resolution) converted by `tools/diagrams_from_ea_html.py`; model and zip are attached to the FRAME release and CI is
started by hand. Only a maintainer with Enterprise Architect can do the export; Claude can drive EA on the
maintainer's computer (computer use) if he allows it – EA scripts cannot be run there, the HTML report works.

### Change the look of the model pages

Generator `tools/model_pages.py` (one class `Site`; page writers `function_page`, `flow_page`, `end_page`,
`un_page`, `un_node_page`, `terminators_index`, `index`; menu `nav`). Agreed layout (with the FRAME Maintainers'
reviewer, December 2026):
- function page: name and breadcrumb → **one** diagram (only Functional Areas and High-Level Functions: their own
  DFD; Low-Level Functions have none) → description → sub-functions table → data stores → data flows → User Needs;
- model start page: DFD0 without a heading; Terminators page: FRAME Context Diagram and top-level terminators;
- tables: full width, fixed column widths in %, most space for the description/content column
  (flows 24/19/19/38, inputs/outputs 26/20/54, User Need number 15 %);
- left menu: tree of functions, terminators, data stores, User Need groups/topics; the lowest level is hidden
  except the open page (`model-nav.js`).
Check a change on all areas (`--areas` empty), not only F3: about 3,400 pages, `mkdocs build` ~2.5 min in Linux.

## Open items (December 2026)

- Release 5.3 (planned 8.1.2027): switch the model pages from the pre-release `5.3-preview` to the release assets.
- PR #6 (switch to Zensical, successor of Material for MkDocs) closed until after 5.3: needs the model generation
  step and a check of the menu tree, `.frame-model` tables and `model-nav.js` under Zensical.
- Reference architectures (NAP, NB, C-ITS, eCall, SSTP) could get generated pages like the FRAME Repository – after 5.3.
- Model text issues seen on the site (fix in FRAME-ITS/FRAME): Functional Area F7 has no dot after the number
  ("F7 Provide…" vs "F1. Provide…"); ten terminators without a mnemonic; data store descriptions all start with the
  same sentence; terminator lists in descriptions lose their line breaks.
- About page: names of the maintainer organisations (needs their consent).
- Online HTML browsers (`docs/uml_models/`, EA HTML reports): Repository = release 5.2 (110 MB), Meta-model still 5.1.1.
  After 5.3 decide whether to keep them next to the generated model pages; every replacement adds its size to the
  git history.

## Environment notes (maintainer's Windows machine)

- Local clone: `C:\work-AI\FRAME-repos\FRAME-online` (FRAME model repository next to it in `..\FRAME`).
- Windows PowerShell 5: a native command writing to stderr stops a script under `$ErrorActionPreference='Stop'`;
  the scripts here use 'Continue' and check `$LASTEXITCODE`.
- Git on the connected folder from a Linux VM is slow (commits up to minutes) and can leave `.git/index.lock`;
  check for it before retrying. Line endings: the repository stores LF, the Windows checkout uses CRLF (warnings
  "LF will be replaced by CRLF" are harmless).
- GitHub: the maintainer pushes and opens the pull requests himself unless the session has write access;
  prepare the commands and the PR text.
