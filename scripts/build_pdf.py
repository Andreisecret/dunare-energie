"""Build paper/raport.pdf from the LaTeX source. See --help for the two engines."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
PRINT_CSS = """
@page { size: A4; margin: 22mm; @bottom-center { content: counter(page); font: 9pt serif; } }
* { box-sizing: border-box; }
body { margin: 0; color: #172027; font: 11pt/1.35 "Times New Roman", "Liberation Serif", serif; }
h1, h2, h3 { line-height: 1.16; margin: 12pt 0 5pt; break-after: avoid; }
h1 { font-size: 15pt; } h2 { font-size: 13pt; } h3 { font-size: 11.5pt; }
.title { font-size: 21pt; } header { margin-bottom: 12pt; }
header p { margin: 3pt 0; }
p { margin: 5pt 0; } ul, ol { margin: 5pt 0; } li { margin-bottom: 2pt; }
table { border-collapse: collapse; margin: 8pt auto; font-size: 10pt; font-variant-numeric: tabular-nums; }
th, td { padding: 2pt 6pt; } thead { border-top: 1pt solid; border-bottom: .5pt solid; }
tbody:last-child { border-bottom: .7pt solid; } tr, figure { break-inside: avoid; }
figure { margin: 8pt 0; text-align: center; } figure p { margin: 0; }
img { max-width: 100%; vertical-align: middle; } figcaption, caption { font-size: 10pt; margin-top: 3pt; }
a { color: #20394c; } math[display="block"] { margin: 7pt auto; }
.page-break { display: block; break-after: page; }
"""


def convert_figures(node, source_dir, temp, pdftoppm):
    """Translate Pandoc's TeX-specific image widths and explicit page breaks."""
    if isinstance(node, list):
        for item in node:
            convert_figures(item, source_dir, temp, pdftoppm)
        return
    if not isinstance(node, dict):
        return
    kind, content = node.get("t"), node.get("c")
    if kind in {"RawBlock", "RawInline"} and content[0] == "latex":
        if content[1].strip() in {r"\clearpage", r"\newpage", r"\pagebreak"}:
            node["c"] = ["html", '<span class="page-break"></span>']
    if kind == "Image":
        attr, _, target = content
        image = (source_dir / target[0]).resolve(strict=True)
        if image.suffix.lower() == ".pdf":
            dest = temp / (image.stem + ".png")
            if not dest.exists():
                if not pdftoppm:
                    raise SystemExit("Install Poppler or pass --pdftoppm to render included PDF figures.")
                subprocess.run([pdftoppm, "-f", "1", "-l", "1", "-singlefile", "-scale-to",
                                "2100", "-png", str(image), str(dest.with_suffix(""))], check=True)
            image = dest
        target[0] = image.as_uri()
        for pair in attr[2]:
            if pair[0] == "width":
                width = re.fullmatch(r"([\d.]*?)\\(?:linewidth|textwidth|columnwidth)", pair[1])
                if width:
                    pair[1] = f"{100 * float(width[1] or 1):g}%"
    for subnode in node.values():
        convert_figures(subnode, source_dir, temp, pdftoppm)


def print_html(html_file):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    # Conda places Qt's DLLs, plugins and helper outside the PyQt6 package.
    qt_root = Path(sys.prefix) / "Library"
    if os.name == "nt" and (qt_root / "bin" / "Qt6Core.dll").exists():
        os.environ["PATH"] = str(qt_root / "bin") + os.pathsep + os.environ["PATH"]
        qt_lib = qt_root / "lib" / "qt6"
        os.environ.setdefault("QT_PLUGIN_PATH", str(qt_lib / "plugins"))
        os.environ.setdefault("QTWEBENGINEPROCESS_PATH", str(qt_lib / "QtWebEngineProcess.exe"))

    from PyQt6.QtCore import QMarginsF, QTimer, QUrl
    from PyQt6.QtGui import QPageLayout, QPageSize
    from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
    from PyQt6.QtWidgets import QApplication

    app = QApplication(["Danube report"])
    profile = QWebEngineProfile()
    page = QWebEnginePage(profile)
    layout = QPageLayout(QPageSize(QPageSize.PageSizeId.A4), QPageLayout.Orientation.Portrait,
                         QMarginsF(22, 22, 22, 22), QPageLayout.Unit.Millimeter)
    result = []

    def done(data):
        result.append(bytes(data))
        app.quit()

    def loaded(ok):
        if ok:
            page.printToPdf(done, layout)
        else:
            app.quit()

    page.loadFinished.connect(loaded)
    page.load(QUrl.fromLocalFile(str(html_file)))
    QTimer.singleShot(60_000, app.quit)
    app.exec()
    if not result or not result[0].startswith(b"%PDF"):
        raise SystemExit("Qt WebEngine could not print the report.")
    return result[0]


def render_pandoc(source, temp, pandoc, pdftoppm):
    if not pandoc:
        raise SystemExit("Install Pandoc or supply its executable with --pandoc.")
    ast = subprocess.check_output([pandoc, "-f", "latex+raw_tex", "-t", "json", source.name],
                                  cwd=source.parent)
    doc = json.loads(ast)
    convert_figures(doc, source.parent, temp, pdftoppm)
    css = temp / "print.css"
    css.write_text(PRINT_CSS, encoding="utf-8")
    html = temp / "report.html"
    subprocess.run([pandoc, "-f", "json", "-t", "html5", "--standalone", "--mathml",
                    "--metadata", "lang=ro", "--css", css.name, "-o", str(html)],
                   input=json.dumps(doc).encode(), cwd=temp, check=True)
    return print_html(html)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "paper" / "raport.tex")
    parser.add_argument("--engine", choices=["auto", "xelatex", "pandoc"], default="auto",
                        help="Prefer XeLaTeX when available, otherwise use Pandoc and Qt WebEngine.")
    parser.add_argument("--pandoc", default=shutil.which("pandoc"))
    parser.add_argument("--pdftoppm", default=shutil.which("pdftoppm"))
    parser.add_argument("--qt-single-process", action="store_true",
                        help="Use Qt's single-process software renderer for the local print job.")
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    with tempfile.TemporaryDirectory() as work:
        temp = Path(work)
        xelatex = shutil.which("xelatex")
        if args.engine == "xelatex" or (args.engine == "auto" and xelatex):
            if not xelatex:
                parser.error("xelatex is missing from PATH")
            cmd = [xelatex, "-halt-on-error", "-interaction=nonstopmode",
                   f"-output-directory={temp}", source.name]
            for _ in range(2):
                subprocess.run(cmd, check=True, cwd=source.parent)
            pdf = (temp / source.with_suffix(".pdf").name).read_bytes()
        else:
            if args.qt_single_process:
                options = os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", "")
                os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = (options + " --single-process --disable-gpu").strip()
                os.environ.setdefault("QT_QUICK_BACKEND", "software")
            pdf = render_pandoc(source, temp, args.pandoc, args.pdftoppm)
        output = source.with_suffix(".pdf")
        output.write_bytes(pdf)
        print(output)


if __name__ == "__main__":
    main()
