# Technion Thesis Typst

> [!WARNING]
> This repo is in very early stages, i was created with help from codex and now is currently being slowly proofed, detailed and improved by human beings on their spare and limited time. use at your own risk, and PR's are always welcome ^_^.

A Typst port of the Technion IIT thesis workflow modeled after
[`eyalroz/technion-iit-thesis`](https://github.com/eyalroz/technion-iit-thesis).

The goal is PDF-level parity with the LaTeX template's thesis structure and
print workflow, while exposing an idiomatic Typst interface.

## Quick Start

1. Install Typst 0.14.2 or newer.
2. Install Python with `pypdf`, or use the bundled Codex Python runtime.
3. Edit `thesis.typ`, `front/`, `main/`, and `back/references.bib`.
4. Build:

```powershell
python scripts/build.py
```

If Typst is not on `PATH`, either set `TYPST_BIN` to the full path of
`typst.exe`, or place the binary at `.tools\typst\typst.exe`. The build script
and tests check both locations. The repository also vendors the Hebrew fonts
used by the template under `fonts/vendor`, and the build script passes that
directory to Typst with `--font-path`.

This compiles an English/main segment, compiles the Hebrew segment in natural
reading order, reverses the Hebrew pages, and writes `build/thesis.pdf`.

For interactive preview with Typst's watcher, use:

```powershell
.\scripts\watch.ps1
```

This wrapper sets `TYPST_FONT_PATHS` and passes `--font-path fonts\vendor`, so
Typst can find the vendored `Noto Sans Hebrew` and `David CLM` fonts. Direct
commands such as `typst watch thesis.typ thesis.pdf` can warn about unknown
Hebrew fonts unless you also pass `--font-path fonts\vendor` or set
`TYPST_FONT_PATHS` yourself.

## Template API

Use the template with:

```typst
#import "src/lib.typ": technion-thesis

#show: technion-thesis.with(
  degree: "phd",
  defense: "after",
  ethics: true,
  metadata: thesis-metadata,
  abstracts: thesis-abstracts,
  abbreviations-list: thesis-abbreviations,
  bibliography-sources: ("/back/references.bib",),
)
```

Supported degrees are `phd`, `msc`, `march`, `mecon`, and `me`.

Set `defense: "before"` to suppress personal acknowledgements in the copies
sent before the thesis defense.

## Why a Build Script?

Typst natively supports Hebrew text direction with `text(lang: "he", dir: rtl)`
and right-side binding with `page(binding: right)`. The original LaTeX class also
reverses the emitted Hebrew pages inside one final PDF for direct printing and
binding. Typst does not currently expose a page-segment shipout reversal feature,
so `scripts/build.py` performs that final PDF assembly step deterministically.

## Reference Audit

The upstream repository is cloned into `.reference/technion-iit-thesis` during
development and ignored by git. See `docs/parity-matrix.md` for the feature map,
Technion rule check, and known limits. See `docs/latex-to-typst-crosswalk.md`
for a file-by-file map from the upstream LaTeX project to this Typst port.

