#!/usr/bin/env python3
"""Bundle the standalone quiz sources into single-file GitHub Pages pages."""
from pathlib import Path
import json
import re

CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8,
      "九": 9, "十": 10, "十一": 11, "十二": 12, "十三": 13, "十四": 14,
      "十五": 15, "十六": 16, "十七": 17}


def ch_no(s: str):
    m = re.search(r"第([一二三四五六七八九十]+)章", s or "")
    if m:
        return CN.get(m.group(1))
    m = re.search(r"^第\s*(\d+)\s*章", s or "")
    if m:
        return int(m.group(1))
    if (s or "").startswith("导论"):
        return 0
    return None


def write_cardch() -> None:
    """按章节导出记忆卡 ID，供两站内置图谱融合艾宾浩斯进度。"""
    cards = json.loads((ROOT / "ebbinghaus/data/cards.json").read_text(encoding="utf-8"))
    for sub, src_name in [("习概", "xi-quiz"), ("毛概", "mao-quiz")]:
        by_ch = {}
        for c in cards:
            if c["sub"] != sub:
                continue
            n = ch_no(c["ch"])
            if n is not None:
                by_ch.setdefault(str(n), []).append(c["id"])
        out = ROOT / "src" / src_name / "data" / "cardch.js"
        out.write_text("window.CARDCH=" + json.dumps(by_ch, ensure_ascii=False, separators=(",", ":")) + ";\n",
                       encoding="utf-8")
        print(f"cardch {sub}: {sum(len(v) for v in by_ch.values())} cards in {len(by_ch)} chapters")

ROOT = Path(__file__).resolve().parents[1]

JOBS = [
    ("xi-quiz", "quiz/xi.html"),
    ("mao-quiz", "quiz/mao.html"),
]

HOME_CSS = """
.home-link{display:inline-block;min-height:32px;font-family:var(--mono);font-size:11px;letter-spacing:.08em;
  text-decoration:none;color:var(--mid);border:1px solid var(--line);
  padding:6px 10px;margin-right:16px;white-space:nowrap}
.home-link:hover{color:var(--ink);border-color:var(--ink)}
@media(max-width:640px){
  .topin{height:auto;display:block;padding:8px 18px 0}
  .home-link{font-size:10px;margin:0 6px 6px 0;padding:6px 9px;min-height:32px;vertical-align:middle}
  .brand{display:block;font-size:18px;letter-spacing:.12em;white-space:nowrap;padding:4px 0 8px}
  .brand span{margin-left:.35em;font-size:13px}
  .tabs{gap:0;display:flex;width:100%;text-align:center}
  .tabs a{flex:1;min-width:0;padding:11px 0;font-size:13px;letter-spacing:0}
  .btn.sm{min-height:34px;padding:8px 12px}
}
"""

HOME_FIX = """<script>(function(){var q=location.search;if(q){var a=document.querySelector('.home-link');if(a)a.href='../index.html'+q;}})();</script>"""


def build(src_name: str, out_name: str) -> None:
    src = ROOT / "src" / src_name
    html = (src / "index.html").read_text(encoding="utf-8")
    css = (src / "styles.css").read_text(encoding="utf-8") + HOME_CSS

    html = re.sub(
        r'<link rel="stylesheet" href="styles\.css">',
        lambda m: "<style>\n" + css.replace("</style", "<\\/style") + "\n</style>",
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
    write_cardch()
    for source, target in JOBS:
        build(source, target)
