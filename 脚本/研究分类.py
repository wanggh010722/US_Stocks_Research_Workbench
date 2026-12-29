"""读者按板块/专题系列与编号查找，type 仅作研究方法标签。"""
from pathlib import Path
from urllib.parse import quote
import json
import re

TYPES = (
    "技术分析", "历史比较与统计检验", "行业与公司基本面研究", "估值与市场预期研究",
    "宏观与政策研究", "资金与市场结构研究", "事件分析与跟踪研究", "综合阶段判断",
)

PUBLIC_SERIES = (
    "00_宏观与市场",
    "02_行业与产业链",
    "03_个股与ETF专题",
    "04_研究方法与交易策略",
)


def iter_series(base_dir):
    base = Path(base_dir)
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir() and not p.name.startswith("."))


def iter_topics(folder):
    path = Path(folder)
    if not path.is_dir():
        return []
    return sorted(path.glob("[0-9][0-9]_*/研究配置.json"))
