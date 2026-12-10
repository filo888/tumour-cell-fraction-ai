"""Injects site/data.json and the repository links into site/template.html -> docs/index.html (served by GitHub Pages).

Run from the repository root:  python site/build_site.py
"""
from pathlib import Path

USER, REPO_NAME = "filo888", "tumour-cell-fraction-ai"
REPO = f"https://github.com/{USER}/{REPO_NAME}"
COLAB = f"https://colab.research.google.com/github/{USER}/{REPO_NAME}/blob/main/notebook/tumour_cell_fraction.ipynb"

ROOT = Path(__file__).resolve().parents[1]
html = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
data = (ROOT / "site" / "data.json").read_text(encoding="utf-8")
html = html.replace("__DATA__", data).replace("__REPO__", REPO).replace("__COLAB__", COLAB)
(ROOT / "docs" / "index.html").write_text(html, encoding="utf-8")
print(f"docs/index.html written ({len(html) // 1024} kB)")
