from pathlib import Path
from 研究分类 import TYPES, PUBLIC_SERIES, iter_topics
import json, argparse, re

p = argparse.ArgumentParser(description="创建新的研究主题底稿目录与研究配置.json")
p.add_argument("--series", required=True, help=f"顶层板块或系列名，公共单篇推荐 {' / '.join(PUBLIC_SERIES)}，大型多册系列可按 05_专题名 新开")
p.add_argument("--topic", required=True, help="研究主题名称")
p.add_argument("--type", required=True, choices=TYPES, help="主要研究类型标签")
p.add_argument("--id", type=int, help="00至99册号；省略时按目标板块自动顺延（从01起）")
p.add_argument("--date", help="资料截止日期（如 2026-12-14）")
p.add_argument("--depth", default="深度", help="研究深度，默认深度")
p.add_argument("--chapter", help="可选，多册系列下研究报告的章节子目录名")
a = p.parse_args()

checks = [a.series, a.topic] + ([a.chapter] if a.chapter else [])
for s in checks:
    if not re.fullmatch(r"[\w（）().、 -]+", s) or s in [".", ".."]:
        p.error("板块名、主题名或章节名不能包含非法路径字符")

root = Path(__file__).resolve().parents[1]
d = root / "研究底稿" / a.series
used_ids = {json.loads(f.read_text(encoding="utf8"))["id"] for f in iter_topics(d)}
if a.id is None:
    cand = max(used_ids, default=0) + 1
    while cand in used_ids:
        cand += 1
    topic_id = cand
else:
    topic_id = a.id

if not 0 <= topic_id < 100 or topic_id in used_ids:
    p.error("册号已存在或超出 00-99 范围")

t = d / f"{topic_id:02}_{a.topic}"
t.mkdir(parents=True, exist_ok=False)
cfg = dict(
    id=topic_id,
    series=a.series,
    title=a.topic,
    type=a.type,
    as_of=a.date,
    status="研究中",
    depth=a.depth,
)
if a.chapter:
    cfg["chapter"] = a.chapter
(t / "研究配置.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
print(t)
