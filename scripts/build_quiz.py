#!/usr/bin/env python3
"""Bundle the standalone quiz sources into single-file GitHub Pages pages."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

JOBS = [
    ("xi-quiz", "quiz/xi.html"),
    ("mao-quiz", "quiz/mao.html"),
]

HOME_CSS = """
.home-link{font-family:var(--mono);font-size:11px;letter-spacing:.08em;
  text-decoration:none;color:var(--mid);border:1px solid var(--line);
  padding:5px 9px;margin-right:16px;white-space:nowrap}
.home-link:hover{color:var(--ink);border-color:var(--ink)}
@media(max-width:560px){.home-link{font-size:10px;margin-right:8px;padding:4px 6px}}
"""

HOME_FIX = """<script>(function(){var q=location.search;if(q){var a=document.querySelector('.home-link');if(a)a.href='../index.html'+q;}})();</script>"""


def build(src_name: str, out_name: str) -> None:
    src = ROOT / "src" / src_name
    html = (src / "index.html").read_text(encoding="utf-8")
    css = (src / "styles.css").read_text(encoding="utf-8") + HOME_CSS

    html = re.sub(
        r'<link rel="stylesheet" href="styles\.css">',
        "<style>\n" + css.replace("</style", "<\\/style") + "\n</style>",
        html,
        count=1,
    )

    def inline(match: re.Match[str]) -> str:
        rel = match.group(1)
        code = (src / rel).read_text(encoding="utf-8")
        return "<script>\n" + code.replace("</script", "<\\/script") + "\n</script>"

    html = re.sub(
        r'<script src="((?:data/[^"]+|app\.js))"></script>',
        inline,
        html,
    )
    html = html.replace(
        '<a class="brand"',
        '<a class="home-link" href="../index.html">资料下载</a>'
        '<a class="home-link" href="stem.html">理工科题库</a>'
        '<a class="home-link" href="../ebbinghaus/index.html">艾宾浩斯复习</a><a class="brand"',
        1,
    )
    html = html.replace("</body>", HOME_FIX + "\n</body>")

    out = ROOT / out_name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"built {out.relative_to(ROOT)} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    for source, target in JOBS:
        build(source, target)
