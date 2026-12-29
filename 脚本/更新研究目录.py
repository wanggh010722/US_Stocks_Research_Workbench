from pathlib import Path
import json, sys, os
from 研究分类 import TYPES, iter_series, iter_topics

root = Path(__file__).resolve().parents[1]
check = "--check" in sys.argv

master_lines = [
    "# US_Equity_Lens 研究总目录",
    "",
    "本目录由 `python -B 脚本/更新研究目录.py` 自动汇总，覆盖全部固定公共板块与多册专题系列的已交付 Word 报告。研究类型仅作标签，不作目录层级。",
    "",
    "默认板块：`00_宏观与市场`（跨标的宏观/利率/波动率/期权与市场周期）、`02_行业与产业链`（跨公司行业与产业链）、`03_个股与ETF专题`（个股或ETF工具专题）、`04_研究方法与交易策略`（通用交易系统/仓位管理/回测方法与财报质量辨析），大型多册专题单开独立编号（如 `01_SOXX与QQQ`、`05_专题名`）。未交付前不建空目录。",
    "",
]

total_delivered = 0
for folder in iter_series(root / "研究底稿"):
    plan = root / "研究计划" / folder.name
    content = ["# " + folder.name + " 研究目录", ""]
    series_rows = []
    for f in iter_topics(folder):
        j = json.loads(f.read_text(encoding="utf8"))
        assert j["type"] in TYPES, (f, j["type"])
        if j["status"] != "已交付":
            continue
        word = (f.parent / j["final_word"]).resolve()
        assert word.is_file() and word.is_relative_to(root / "研究报告" / folder.name), (f, word)
        rel_plan = Path(os.path.relpath(word, plan)).as_posix()
        rel_root = Path(os.path.relpath(word, root)).as_posix()
        content.append(f"- [{j['id']:02} {j['title']}]({rel_plan})　{j['as_of']}")
        series_rows.append((j["id"], j["title"], rel_root, j["type"], j.get("as_of") or ""))
    dst = plan / "研究目录.md"
    if series_rows or dst.exists():
        val = "\n".join(content) + "\n"
        if check:
            assert dst.exists() and dst.read_text(encoding="utf8") == val, f"系列目录不同步: {dst}"
        else:
            plan.mkdir(parents=True, exist_ok=True)
            dst.write_text(val, encoding="utf8")
    print(folder.name, len(series_rows))
    if series_rows:
        total_delivered += len(series_rows)
        plan_rel = Path(os.path.relpath(dst, root)).as_posix()
        master_lines.append(f"## {folder.name}（{len(series_rows)} 篇）")
        master_lines.append("")
        master_lines.append(f"板块目录：[{folder.name} 研究目录]({plan_rel})")
        master_lines.append("")
        master_lines.append("| 编号 | 报告标题（可编辑 Word） | 研究类型标签 | 数据截止 |")
        master_lines.append("|---|---|---|---|")
        for tid, title, rel_root, ttype, as_of in series_rows:
            master_lines.append(f"| {tid:02} | [{title}]({rel_root}) | {ttype} | {as_of} |")
        master_lines.append("")

master_dst = root / "研究总目录.md"
master_val = "\n".join(master_lines).rstrip() + "\n"
if check:
    assert master_dst.exists() and master_dst.read_text(encoding="utf8") == master_val, f"总目录不同步: {master_dst}"
else:
    master_dst.write_text(master_val, encoding="utf8")
print("总计已交付", total_delivered)
