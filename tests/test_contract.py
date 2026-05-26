import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, TextStringObject


ROOT = Path(__file__).resolve().parents[1]
REFERENCE_PDF = Path.home() / "Downloads" / "technion_iit_thesis.pdf"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def require_file(path):
    file_path = ROOT / path
    if not file_path.exists():
        raise AssertionError(f"Missing required file: {path}")
    return file_path


def load_build_module():
    path = require_file("scripts/build.py")
    spec = importlib.util.spec_from_file_location("technion_typst_build", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_labeled_pdf(path, labels):
    writer = PdfWriter()
    for label in labels:
        writer.add_blank_page(width=595, height=842)
        writer.pages[-1][NameObject("/TestLabel")] = TextStringObject(label)
    with path.open("wb") as handle:
        writer.write(handle)


def read_labels(path):
    return [page.get("/TestLabel") for page in PdfReader(str(path)).pages]


def find_typst():
    env = os.environ.get("TYPST_BIN")
    candidates = [
        Path(env) if env else None,
        ROOT / ".tools" / "typst" / "typst.exe",
        ROOT / ".tools" / "typst" / "typst",
    ]
    for candidate in candidates:
        if candidate and candidate.exists():
            return str(candidate)
    return shutil.which("typst")


class ProjectContractTests(unittest.TestCase):
    def test_repository_shape_matches_package_plus_sample_plan(self):
        required_paths = [
            "typst.toml",
            "src/lib.typ",
            "thesis.typ",
            "front/abstract.typ",
            "front/abbreviations.typ",
            "main/intro.typ",
            "main/prelims.typ",
            "main/mainchap1.typ",
            "main/conclusion.typ",
            "main/appendix1.typ",
            "back/references.bib",
            "scripts/build.py",
            "scripts/watch.ps1",
            "docs/parity-matrix.md",
            "README.md",
            "NOTICE.md",
        ]
        for path in required_paths:
            require_file(path)

    def test_typst_template_exposes_planned_api_and_core_layout_features(self):
        lib = read("src/lib.typ")
        for token in [
            "#let technion-thesis",
            "degree:",
            "defense:",
            "draft:",
            "ethics:",
            "abbreviations:",
            "include-unused-abbreviations:",
            "bibliography-sources:",
            "bibliography-style:",
            "alphanumeric",
            "segment:",
            "lang: \"he\"",
            "dir: rtl",
            "binding: right",
            "pagebreak(to: \"odd\"",
            "outline(",
            "bibliography(",
            "List of Figures",
            "Notation and Abbreviations",
            "Hebrew Abstract",
        ]:
            self.assertIn(token, lib)

    def test_sample_thesis_uses_idiomatic_show_rule_and_split_segments(self):
        thesis = read("thesis.typ")
        for token in [
            "#import \"src/lib.typ\": technion-thesis",
            "#show: technion-thesis.with(",
            "segment: sys.inputs.at(\"segment\", default: \"all\")",
            "#include \"front/abstract.typ\"",
            "#include \"front/abbreviations.typ\"",
            "#include \"main/intro.typ\"",
            "#include \"main/prelims.typ\"",
            "#include \"main/mainchap1.typ\"",
            "#include \"main/conclusion.typ\"",
            "#include \"main/appendix1.typ\"",
            "bibliography-style: \"alphanumeric\"",
        ]:
            self.assertIn(token, thesis)

    def test_main_sample_files_track_upstream_latex_example_content(self):
        expected_tokens = {
            "main/intro.typ": [
                "Here you can introduce the field",
                "Thesis options and appearance",
                "David CLM font family",
                "thesis.typ",
                "--font-path",
            ],
            "main/prelims.typ": [
                "von Neumann model",
                "Acronyms and abbreviations",
                "front/abbreviations.typ",
                "Notation and Abbreviations",
            ],
            "main/mainchap1.typ": [
                "A main chapter",
                "Results... and theorem-like environments",
                "e = m c^2",
                "A nice algorithm",
                "Two circles and a wavy line",
                "src/lib.typ",
            ],
            "main/conclusion.typ": [
                "Conclusion and open questions",
                "Open questions for future research",
                "A question in brief",
            ],
            "main/appendix1.typ": [
                "Some sort of an appendix",
                "A Flower",
                "Hebrew parts of thesis",
            ],
        }
        generic_placeholder_tokens = [
            "This sample thesis demonstrates",
            "The sample content is intentionally modest",
            "Appendix Example",
        ]
        latex_specific_visible_tokens = [
            "misc/thesis-fields.tex",
            "front/abbrevs.tex",
            "\\gls",
            "\\autoref",
            "Overleaf",
            "TeXLive",
            "algorithmicx",
            "iitthesis-extra.sty",
            "amsthm",
            "ntheorem",
            "thmtools",
            "Hebrew babel",
            "fullpageDraft",
            "beforeDefense",
            "noabbrevs",
        ]

        for path, tokens in expected_tokens.items():
            content = read(path)
            for token in tokens:
                self.assertIn(token, content, f"{path} should include upstream sample content: {token}")
            for token in generic_placeholder_tokens:
                self.assertNotIn(token, content, f"{path} still has generic placeholder content")
            for token in latex_specific_visible_tokens:
                self.assertNotIn(token, content, f"{path} should use Typst-specific guidance instead of {token}")

    def test_theorem_proof_and_algorithm_helpers_match_reference_visual_contract(self):
        lib = read("src/lib.typ")
        chapter = read("main/mainchap1.typ")

        for token in [
            "stroke: (left: 1pt + black)",
            "stroke: 0.5pt + gray",
            "stroke: 0.5pt + black",
            "$square$",
        ]:
            self.assertNotIn(token, lib)

        for token in [
            "#let theorem-counter",
            "#let statement-counter",
            "#let algorithm-line",
            "figure.caption(position: top",
            "separator: [ ]",
            "line(length: 100%",
            "kind: \"algorithm\"",
        ]:
            self.assertIn(token, lib)

        for token in [
            "#theorem[",
            "#corollary[",
            "#definition[",
            "#lemma[",
            "#proposition[",
            "#observation[",
            "#algorithm-line(1",
            "#algorithm-line(4",
        ]:
            self.assertIn(token, chapter)

    def test_contents_outline_uses_reference_like_spacing(self):
        lib = read("src/lib.typ")

        for token in [
            "#let technion-outline",
            "show outline.entry.where(level: 1):",
            "show outline.entry.where(level: 2):",
            "show outline.entry.where(level: 3):",
            "0.72em,",
            "0.28em,",
            "0.22em,",
            "it.inner()",
            "it.indented(it.prefix(), inner)",
            "#text(28pt, weight: \"bold\")[Contents]",
            "#outline(title: none",
            "#technion-outline()",
        ]:
            self.assertIn(token, lib)

    def test_build_script_reverses_hebrew_pages_when_assembling_final_pdf(self):
        build = load_build_module()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            english = tmp_path / "english.pdf"
            hebrew = tmp_path / "hebrew.pdf"
            output = tmp_path / "final.pdf"
            write_labeled_pdf(english, ["en-1", "en-2"])
            write_labeled_pdf(hebrew, ["he-1", "he-2", "he-3"])

            build.assemble_final_pdf(english, hebrew, output)

            self.assertEqual(
                read_labels(output),
                ["en-1", "en-2", "he-3", "he-2", "he-1"],
            )

    def test_build_script_exposes_repo_local_font_path_when_fonts_are_vendored(self):
        build = load_build_module()
        vendor = ROOT / "fonts" / "vendor"

        self.assertEqual(
            build.typst_font_args(),
            ["--font-path", str(vendor)],
        )

    def test_watch_helper_exposes_repo_local_font_path_for_preview_compiles(self):
        watch = read("scripts/watch.ps1")
        readme = read("README.md")

        for token in [
            "TYPST_FONT_PATHS",
            "fonts\\vendor",
            "--font-path",
            "typst",
            "watch",
        ]:
            self.assertIn(token, watch)
        self.assertIn("scripts\\watch.ps1", readme)
        self.assertIn("TYPST_FONT_PATHS", readme)

    def test_official_hebrew_fonts_are_vendored_with_license_notes(self):
        required_fonts = [
            "fonts/vendor/NotoSansHebrew-Regular.ttf",
            "fonts/vendor/NotoSansHebrew-Bold.ttf",
            "fonts/vendor/DavidCLM-Medium.otf",
            "fonts/vendor/DavidCLM-Bold.otf",
        ]
        for path in required_fonts:
            self.assertGreater(require_file(path).stat().st_size, 1024)

        notice = read("NOTICE.md")
        for token in [
            "Noto Sans Hebrew",
            "SIL Open Font License",
            "David CLM",
            "Culmus",
            "GPL",
        ]:
            self.assertIn(token, notice)

    def test_parity_matrix_records_upstream_current_rules_and_typst_limitations(self):
        matrix = read("docs/parity-matrix.md")
        for token in [
            "eyalroz/technion-iit-thesis",
            "iitthesis.cls",
            "iitthesis-extra.sty",
            "Typst 0.14.2",
            "page(binding: right)",
            "text(lang: \"he\", dir: rtl)",
            "reverse-page-order",
            "Technion thesis editing instructions",
            "Technion thesis submission instructions",
        ]:
            self.assertIn(token, matrix)

    def test_typst_sample_compiles_for_english_and_hebrew_segments_when_available(self):
        typst = find_typst()
        if not typst:
            self.skipTest("Typst compiler is not installed")
        build = load_build_module()
        font_args = build.typst_font_args()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            font_list = subprocess.run(
                [typst, "fonts", "--font-path", str(ROOT / "fonts" / "vendor")],
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=120,
            )
            self.assertEqual(font_list.returncode, 0, font_list.stdout)
            self.assertIn("Noto Sans Hebrew", font_list.stdout)
            self.assertIn("David CLM", font_list.stdout)

            commands = [
                [typst, "compile", "--root", str(ROOT), *font_args, "--input", "segment=english", str(ROOT / "thesis.typ"), str(tmp_path / "english.pdf")],
                [typst, "compile", "--root", str(ROOT), *font_args, "--input", "segment=hebrew", str(ROOT / "thesis.typ"), str(tmp_path / "hebrew.pdf")],
                [typst, "compile", "--root", str(ROOT), *font_args, "--input", "segment=english", "--input", "defense=before", str(ROOT / "thesis.typ"), str(tmp_path / "before-defense.pdf")],
                [sys.executable, str(ROOT / "scripts" / "build.py"), "--skip-compile", "--english-pdf", str(tmp_path / "english.pdf"), "--hebrew-pdf", str(tmp_path / "hebrew.pdf"), "--output", str(tmp_path / "final.pdf")],
            ]
            for command in commands:
                result = subprocess.run(
                    command,
                    cwd=ROOT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    timeout=120,
                )
                self.assertEqual(result.returncode, 0, result.stdout)
            final = tmp_path / "final.pdf"
            self.assertTrue(final.exists())
            reader = PdfReader(str(final))
            self.assertGreater(len(reader.pages), 4)
            self.assertEqual(reader.metadata.title, "Thesis Title")
            self.assertEqual(reader.metadata.author, "Name of Author")
            for page in reader.pages:
                self.assertAlmostEqual(float(page.mediabox.width), 595.2756, delta=1)
                self.assertAlmostEqual(float(page.mediabox.height), 841.8898, delta=1)

            text = "\n".join(page.extract_text() or "" for page in reader.pages)
            for token in ["Contents", "Abstract", "Notation and Abbreviations", "Introduction", "Bibliography"]:
                self.assertIn(token, text)
            for token in [
                "Thesis Title",
                "Name of Author",
                "At this point you write the abstract of your work, in the main language",
                "c the speed of light",
                "DIY do it yourself",
                "Chapter 1",
                "Chapter 3",
                "Appendix A",
                "Two circles and a wavy line",
                "A Flower",
            ]:
                self.assertIn(token, text)
            self.assertRegex(
                text,
                r"Probability inequalities for sums of bounded random\s+variables",
            )
            normalized_text = text.replace("\xa0", " ")
            self.assertIn("3.1 Two circles and a wavy line", normalized_text)
            self.assertIn("3.1 Two circles and a wavy line. 12", normalized_text)
            self.assertIn("A.1 A Flower", normalized_text)
            for token in [
                "Theorem 3.1",
                "Corollary 3.2",
                "Definition 3.3.1",
                "Lemma 3.3.2",
                "Proof of Theorem 3.1",
                "Proposition 3.3.3",
                "Observation 3.3.4",
                "■",
            ]:
                self.assertIn(token, normalized_text)
            algorithm_caption = normalized_text.find("Algorithm 3.1 A nice algorithm")
            algorithm_first_line = normalized_text.find("1: for")
            algorithm_end_line = normalized_text.find("4: end for")
            self.assertGreaterEqual(algorithm_caption, 0)
            self.assertGreaterEqual(algorithm_first_line, 0)
            self.assertGreaterEqual(algorithm_end_line, 0)
            self.assertLess(algorithm_caption, algorithm_first_line)
            self.assertLess(algorithm_first_line, algorithm_end_line)
            for token in ["[CSRL01]", "[Hoe63]", "[Knu73]", "[Yao77]"]:
                self.assertIn(token, normalized_text)
            self.assertNotIn("[1] W. Hoeffding", normalized_text)
            for token in [
                "Improved Methods for the Cultivation of Lettuce",
                "Figure 0.1",
                "IIT Israel Institute of Technology",
                "RTL Right-to-left text direction",
                "PDF Portable Document Format",
            ]:
                self.assertNotIn(token, normalized_text)
            if REFERENCE_PDF.exists():
                self.assertEqual(len(reader.pages), len(PdfReader(str(REFERENCE_PDF)).pages))

            before_text = "\n".join(
                page.extract_text() or "" for page in PdfReader(str(tmp_path / "before-defense.pdf")).pages
            )
            self.assertIn("The generous financial help of the Technion is gratefully acknowledged.", before_text)
            self.assertNotIn("I thank my advisor", before_text)


if __name__ == "__main__":
    unittest.main()
