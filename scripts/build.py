from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path

from pypdf import PdfReader, PdfWriter


ROOT = Path(__file__).resolve().parents[1]
FONT_VENDOR = ROOT / "fonts" / "vendor"


def find_typst() -> str:
    env = os.environ.get("TYPST_BIN")
    candidates = [
        Path(env) if env else None,
        ROOT / ".tools" / "typst" / "typst.exe",
        ROOT / ".tools" / "typst" / "typst",
    ]
    for candidate in candidates:
        if candidate and candidate.exists():
            return str(candidate)
    discovered = shutil.which("typst")
    if discovered:
        return discovered
    raise SystemExit(
        "Typst was not found. Install Typst 0.14.2+ or set TYPST_BIN to the compiler path."
    )


def typst_font_args() -> list[str]:
    if FONT_VENDOR.exists():
        return ["--font-path", str(FONT_VENDOR)]
    return []


def compile_segment(
    typst: str,
    thesis: Path,
    output: Path,
    segment: str,
    *,
    degree: str,
    defense: str,
    draft: bool,
    ethics: bool,
    abbreviations: bool,
    include_unused_abbreviations: bool,
) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [
        typst,
        "compile",
        "--root",
        str(ROOT),
        *typst_font_args(),
        "--input",
        f"segment={segment}",
        "--input",
        f"degree={degree}",
        "--input",
        f"defense={defense}",
        "--input",
        f"draft={str(draft).lower()}",
        "--input",
        f"ethics={str(ethics).lower()}",
        "--input",
        f"abbreviations={str(abbreviations).lower()}",
        "--input",
        f"include-unused-abbreviations={str(include_unused_abbreviations).lower()}",
        str(thesis),
        str(output),
    ]
    subprocess.run(command, cwd=ROOT, check=True)


def assemble_final_pdf(english_pdf: Path, hebrew_pdf: Path, output_pdf: Path) -> None:
    writer = PdfWriter()
    english = PdfReader(str(english_pdf))
    hebrew = PdfReader(str(hebrew_pdf))

    if english.metadata:
        writer.add_metadata(dict(english.metadata))

    for page in english.pages:
        writer.add_page(page)
    for page in reversed(hebrew.pages):
        writer.add_page(page)

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    with output_pdf.open("wb") as handle:
        writer.write(handle)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the Technion Typst thesis PDF.")
    parser.add_argument("--thesis", type=Path, default=ROOT / "thesis.typ")
    parser.add_argument("--build-dir", type=Path, default=ROOT / "build")
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "thesis.pdf")
    parser.add_argument("--english-pdf", type=Path)
    parser.add_argument("--hebrew-pdf", type=Path)
    parser.add_argument("--skip-compile", action="store_true")
    parser.add_argument("--degree", default="phd", choices=["phd", "msc", "march", "mecon", "me"])
    parser.add_argument("--defense", default="after", choices=["before", "after"])
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--no-ethics", dest="ethics", action="store_false")
    parser.set_defaults(ethics=True)
    parser.add_argument("--no-abbreviations", dest="abbreviations", action="store_false")
    parser.set_defaults(abbreviations=True)
    parser.add_argument("--include-unused-abbreviations", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    english_pdf = args.english_pdf or args.build_dir / "thesis-english.pdf"
    hebrew_pdf = args.hebrew_pdf or args.build_dir / "thesis-hebrew-natural.pdf"

    if not args.skip_compile:
        typst = find_typst()
        compile_segment(
            typst,
            args.thesis,
            english_pdf,
            "english",
            degree=args.degree,
            defense=args.defense,
            draft=args.draft,
            ethics=args.ethics,
            abbreviations=args.abbreviations,
            include_unused_abbreviations=args.include_unused_abbreviations,
        )
        compile_segment(
            typst,
            args.thesis,
            hebrew_pdf,
            "hebrew",
            degree=args.degree,
            defense=args.defense,
            draft=args.draft,
            ethics=args.ethics,
            abbreviations=args.abbreviations,
            include_unused_abbreviations=args.include_unused_abbreviations,
        )

    assemble_final_pdf(english_pdf, hebrew_pdf, args.output)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
