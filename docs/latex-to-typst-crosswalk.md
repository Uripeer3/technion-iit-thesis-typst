# LaTeX to Typst Crosswalk

This document maps the upstream `eyalroz/technion-iit-thesis` LaTeX files to
their Typst equivalents in this repository. It focuses on feature parity,
intentional API changes, and places where Typst required a compromise or a
build-time workaround.

Reference clone audited: [`../.reference/technion-iit-thesis`](../.reference/technion-iit-thesis)
at commit `ffd8b44895fda616cc328f7a31bb1fde7d6949a1`.

## Core Template Files

| LaTeX file | Main features | Typst counterpart | Changes and compromises |
| --- | --- | --- | --- |
| [`thesis.tex`](../.reference/technion-iit-thesis/thesis.tex) | User-facing document root; selects class options; imports metadata, abstract, abbreviations, extras, chapters, appendix, and back matter. | [`../thesis.typ`](../thesis.typ), [`../src/lib.typ`](../src/lib.typ), [`../scripts/build.py`](../scripts/build.py) | LaTeX uses class options and commands such as `\makefrontmatter` and `\makebackmatter`; Typst uses `#show: technion-thesis.with(...)`. The final PDF is built through `scripts/build.py` because Typst cannot reverse only the Hebrew page segment inside one compile. |
| [`misc/iitthesis.cls`](../.reference/technion-iit-thesis/misc/iitthesis.cls) | Main thesis class; degree options; draft/before-defense/abbreviation/ethics options; page geometry; English and Hebrew cover/title/acknowledgement/abstract pages; ToC, list of figures, bibliography, Hebrew reverse-order shipout. | [`../src/lib.typ`](../src/lib.typ), [`../scripts/build.py`](../scripts/build.py) | Ported as an idiomatic Typst template instead of command parity. Page geometry, front matter, Hebrew pages, and modes are implemented in Typst; Hebrew segment reversal moved to Python PDF assembly. BibLaTeX/glossaries internals are replaced with structured Typst data and helper functions. |
| [`misc/iitthesis-extra.sty`](../.reference/technion-iit-thesis/misc/iitthesis-extra.sty) | Optional thesis authoring helpers: theorem-like environments, proof blocks, algorithms, package workarounds, and sample-author convenience machinery. | [`../src/lib.typ`](../src/lib.typ), [`../main/mainchap1.typ`](../main/mainchap1.typ) | Implemented lightweight theorem, proof, note, and algorithm helpers. This is visual/workflow parity, not package parity: Typst does not reproduce `ntheorem`, `algorithmicx`, or all LaTeX package interactions. |
| [`misc/thesis-fields.tex`](../.reference/technion-iit-thesis/misc/thesis-fields.tex) | Bilingual metadata commands for author, title, discipline, supervision, publication information, ethics statement, dates, acknowledgements, and bibliography source. | [`../thesis.typ`](../thesis.typ), [`../front/abstract.typ`](../front/abstract.typ), [`../front/abbreviations.typ`](../front/abbreviations.typ), [`../back/references.bib`](../back/references.bib), [`../back/references.typ`](../back/references.typ) | LaTeX mutable commands became a structured Typst dictionary passed as `metadata:`. Publication info is inline Typst content rather than a butchered BibLaTeX print. Main bibliography sources remain BibTeX-like, but alpha labels are mirrored through `back/references.typ`. |
| [`misc/my-general.tex`](../.reference/technion-iit-thesis/misc/my-general.tex) | General user macros and packages, with `graphicx` in the sample. | [`../main/appendix1.typ`](../main/appendix1.typ), [`../src/lib.typ`](../src/lib.typ) | No direct Typst macro bag was created. Typst image inclusion and reusable functions live where needed; arbitrary user convenience definitions can be added to `thesis.typ` or separate `.typ` modules. |
| [`misc/my-thesis-specific.tex`](../.reference/technion-iit-thesis/misc/my-thesis-specific.tex) | Thesis-specific sample helpers, mainly dummy-text generation. | [`../main/mainchap1.typ`](../main/mainchap1.typ), [`../main/intro.typ`](../main/intro.typ) | LaTeX dummy text and `\qbfox` are represented as literal Typst sample text. Typst has no need for `lipsum` just to make this sample compile. |

## Front Matter Files

| LaTeX file | Main features | Typst counterpart | Changes and compromises |
| --- | --- | --- | --- |
| [`front/abstract.tex`](../.reference/technion-iit-thesis/front/abstract.tex) | Defines English abstract and Hebrew extended abstract; demonstrates page breaks, RTL text, section headings, and guidance text. | [`../front/abstract.typ`](../front/abstract.typ), [`../src/lib.typ`](../src/lib.typ) | Typst exports `abstract-english` and `abstract-hebrew` values consumed by the template. Hebrew uses native `text(lang: "he", dir: rtl)`. Page reversal is not in this file; it happens during final PDF assembly. |
| [`front/abbrevs.tex`](../.reference/technion-iit-thesis/front/abbrevs.tex) | Defines notation and acronyms through LaTeX glossary commands; supports used/unused filtering and page lists. | [`../front/abbreviations.typ`](../front/abbreviations.typ), [`../src/lib.typ`](../src/lib.typ) | Replaced the glossary engine with structured Typst entries. The sample supports a `used` flag and an `include-unused-abbreviations` option, but it does not automatically collect use sites or page lists like a full LaTeX glossary workflow. |
| [`front/personal-acks.tex`](../.reference/technion-iit-thesis/front/personal-acks.tex) | Personal acknowledgements, hidden in pre-defense mode. | [`../thesis.typ`](../thesis.typ), [`../src/lib.typ`](../src/lib.typ) | The acknowledgement text is part of `metadata.acknowledgements`. The visibility rule is controlled by `defense: "before"` or `defense: "after"` rather than a separate LaTeX input file. |
| [`front/pubinfo.bib`](../.reference/technion-iit-thesis/front/pubinfo.bib) | Publication list used in acknowledgements through the upstream `butcheredbibliography` mechanism. | [`../thesis.typ`](../thesis.typ) | The sample publication list is rendered as Typst content in the metadata. This avoids needing a second bibliography processor, but it means publication-list formatting is manual unless we later add a dedicated Typst helper. |

## Main Matter Files

| LaTeX file | Main features | Typst counterpart | Changes and compromises |
| --- | --- | --- | --- |
| [`main/intro.tex`](../.reference/technion-iit-thesis/main/intro.tex) | Introductory chapter; explains template options, fonts, class behavior, and thesis structure. | [`../main/intro.typ`](../main/intro.typ), [`../README.md`](../README.md), [`../scripts/watch.ps1`](../scripts/watch.ps1) | Content was adapted from LaTeX-specific guidance to Typst-specific guidance. Font notes now explain vendored fonts and `--font-path`/`TYPST_FONT_PATHS` instead of TeX font setup. |
| [`main/prelims.tex`](../.reference/technion-iit-thesis/main/prelims.tex) | Preliminary chapter; sample sections; notation and abbreviation discussion. | [`../main/prelims.typ`](../main/prelims.typ), [`../front/abbreviations.typ`](../front/abbreviations.typ) | Typst keeps the same sample role but uses structured abbreviation data. Automatic glossary indexing is not implemented. |
| [`main/mainchap1.tex`](../.reference/technion-iit-thesis/main/mainchap1.tex) | Main sample chapter; citations, equations, theorem-like environments, proof blocks, figures, algorithms, labels, cross-references, subsections. | [`../main/mainchap1.typ`](../main/mainchap1.typ), [`../src/lib.typ`](../src/lib.typ), [`../back/references.bib`](../back/references.bib) | Most visual elements are recreated with Typst helpers. The theorem and algorithm APIs are Typst-native and intentionally not LaTeX-compatible. Some LaTeX package behavior, especially algorithmicx layout details, is approximated rather than cloned byte-for-byte. |
| [`main/conclusion.tex`](../.reference/technion-iit-thesis/main/conclusion.tex) | Conclusion chapter with sections, cross-references, and summary/open-question structure. | [`../main/conclusion.typ`](../main/conclusion.typ) | Direct content/structure port. Cross-references use Typst labels and references. |
| [`main/appendix1.tex`](../.reference/technion-iit-thesis/main/appendix1.tex) | Appendix sample; appendix numbering; images; bibliography-style discussion. | [`../main/appendix1.typ`](../main/appendix1.typ), [`../thesis.typ`](../thesis.typ), [`../src/lib.typ`](../src/lib.typ) | Appendix mode is explicit in `thesis.typ` via heading numbering and counter updates. Typst does not have the same appendix package machinery, so figure/equation numbering is controlled by template logic. |

## Bibliography Files

| LaTeX file | Main features | Typst counterpart | Changes and compromises |
| --- | --- | --- | --- |
| [`back/general.bib`](../.reference/technion-iit-thesis/back/general.bib) | Large sample BibTeX database; BibLaTeX `trad-alpha` output in the reference PDF. | [`../back/references.bib`](../back/references.bib), [`../back/references.typ`](../back/references.typ), [`../src/lib.typ`](../src/lib.typ) | The Typst sample keeps only the entries used by the exported reference sample. Typst's built-in `alphanumeric` style is citation-oriented and not a full BibTeX alpha bibliography match, so the sample uses `back/references.typ` for exact visible alpha labels and bibliography text. |
| [`front/pubinfo.bib`](../.reference/technion-iit-thesis/front/pubinfo.bib) | Separate bibliography-like data for publications listed in acknowledgements. | [`../thesis.typ`](../thesis.typ) | Rendered manually in metadata instead of parsed as a second bibliography. This is simpler and deterministic, but less reusable for a long publication list. |

## Build And Asset Files

| Upstream file | Main features | Typst counterpart | Changes and compromises |
| --- | --- | --- | --- |
| [`Makefile`](../.reference/technion-iit-thesis/Makefile) | LaTeX build orchestration with TeX/Biber/MakeIndex-style workflow. | [`../scripts/build.py`](../scripts/build.py) | Replaced with a Python build script that calls Typst twice and uses `pypdf` to reverse/merge the Hebrew segment. |
| [`.latexmkrc`](../.reference/technion-iit-thesis/.latexmkrc) | Latexmk configuration for repeated LaTeX builds. | [`../scripts/watch.ps1`](../scripts/watch.ps1), [`../README.md`](../README.md) | Typst has a built-in watcher, but the project wrapper adds the vendored font path so Hebrew fonts resolve during preview. |
| [`graphics/mygraphic1.pdf`](../.reference/technion-iit-thesis/graphics/mygraphic1.pdf), [`graphics/mygraphic2.png`](../.reference/technion-iit-thesis/graphics/mygraphic2.png) | Sample graphics used by appendix/main content. | [`../main/appendix1.typ`](../main/appendix1.typ), [`../main/mainchap1.typ`](../main/mainchap1.typ) | The Typst sample uses native Typst drawing/figure content for the visual examples rather than copying every upstream asset. EPS fallbacks are omitted because Typst targets modern PDF/image workflows. |
| [`README.md`](../.reference/technion-iit-thesis/README.md) | Upstream usage documentation for the LaTeX class and sample thesis. | [`../README.md`](../README.md), [`../docs/parity-matrix.md`](parity-matrix.md), this file | Documentation was rewritten around Typst installation, the `technion-thesis.with(...)` API, vendored fonts, and the final build script. |

## Cross-Cutting Differences

| Area | LaTeX behavior | Typst behavior | Compromise |
| --- | --- | --- | --- |
| Public API | Class options and many commands mutate internal class state. | One `technion-thesis.with(...)` show rule receives structured metadata and options. | Users must learn Typst data structures instead of LaTeX command fields. This is more idiomatic Typst but not command-compatible. |
| Hebrew page order | `iitthesis.cls` reverses Hebrew pages during shipout. | Typst compiles the Hebrew segment in natural order. | `scripts/build.py` reverses Hebrew pages after Typst export. A single raw Typst PDF is not final Technion-ready output. |
| Bibliography | BibLaTeX handles alpha labels, sorting, title placement, and bibliography formatting. | Typst handles normal bibliography styles, but alpha parity needs helper data. | Exact sample alpha output uses manual `back/references.typ` entries plus hidden native bibliography for citation validity. |
| Abbreviations | Glossaries package can collect entries and page lists. | Structured Typst entries are rendered directly. | No automatic page-list collection or glossary indexing yet. |
| Algorithms | `algorithmicx`/LaTeX ecosystem supplies mature algorithm layout. | Custom Typst helper renders the sample visual contract. | Good sample parity, but not a full algorithmic language or package clone. |
| Theorem-like environments | `ntheorem` and LaTeX counters/styles. | Custom Typst counters and blocks. | Visual parity for sample cases; fewer knobs than the LaTeX package ecosystem. |
| Font lookup | TeX engine/font setup handles configured fonts through TeX tooling. | Typst only sees system fonts and explicit font paths. | Vendored Hebrew fonts require `--font-path fonts\vendor`, `TYPST_FONT_PATHS`, `scripts/watch.ps1`, or `scripts/build.py`. |
| Visual exactness | Reference output is shaped by LaTeX defaults, packages, and TeX line breaking. | Typst uses different defaults and layout algorithms. | Several pages require hand-tuned spacing. The target is practical visual parity, not byte-identical output. |

