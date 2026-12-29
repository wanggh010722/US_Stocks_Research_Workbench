"""六组自设教学算例，不含市场行情，不属于交易回测。"""
import json
import math
from pathlib import Path

def cumulative(returns, leverage=1):
    return math.prod(1 + leverage * value for value in returns) - 1

results = {
    "scope": "全部输入为教学假设；百分比字段以小数表示；非公司预测或实证回测",
    "depreciation": {
        "unit": "万元", "cost": 600, "residual": 0,
        "assumptions": "新资产全年直线折旧；不考虑税款和其他变化；不是存量资产估计变更公式",
        "years": [4, 6], "expense": [600 / 4, 600 / 6],
        "pretax_profit_difference": 600 / 4 - 600 / 6,
        "purchase_cash_both_cases": 600,
    },
    "eps": {
        "net_income_yi_yuan": 10, "weighted_diluted_shares_yi": [10, 9.8],
        "formula": "EPS=净利润/加权平均稀释股数",
        "eps_yuan": [10 / 10, 10 / 9.8],
        "eps_growth": (10 / 9.8) / (10 / 10) - 1,
    },
    "cash_flow": {
        "unit": "亿元", "operating_cash": 120, "cash_capex": 50,
        "assumed_one_time_delayed_payment": 20,
        "formula": "简化FCF=CFO-现金资本支出；情景值再减一次延迟付款贡献",
        "simplified_fcf": 120 - 50, "timing_adjusted_scenario": 120 - 50 - 20,
    },
    "refinancing": {
        "unit": "亿元/年", "debt_balance_yi_yuan": 100,
        "old_rate": 0.03, "new_rate": 0.06,
        "assumptions": "全额按新利率续借，余额不变，不考虑套保、税款和手续费",
        "formula": "新增年利息=债务余额*(新利率-旧利率)",
        "incremental_interest": 100 * (0.06 - 0.03),
    },
    "daily_leverage": {
        "assumptions": "无费用、无融资成本、每日精确三倍；非实际ETF业绩",
        "formula": "累计收益=各日(1+倍数*日收益)连乘-1",
        "paths": [
            {"returns": path, "index": cumulative(path), "ideal_3x": cumulative(path, 3),
             "three_times_index": 3 * cumulative(path)}
            for path in ([0.1, -1 / 11], [0.1, 0.1])
        ],
    },
    "multiple_testing": {
        "tests": 20, "false_positive_rate_each": 0.05,
        "assumptions": "检验相互独立且零假设均成立；真实策略通常不满足独立假设",
        "formula": "至少一次误报=1-(1-每次误报率)^检验次数",
        "at_least_one_false_positive": 1 - 0.95 ** 20,
        "limit": "不是任何实际策略的PBO估计",
    },
}
assert math.isclose(results["daily_leverage"]["paths"][0]["index"], 0, abs_tol=1e-12)
assert math.isclose(results["daily_leverage"]["paths"][0]["ideal_3x"], -3 / 55)
assert math.isclose(results["daily_leverage"]["paths"][1]["ideal_3x"], 0.69)
assert results["depreciation"]["pretax_profit_difference"] == 50
assert results["cash_flow"]["timing_adjusted_scenario"] == 50
out = Path(__file__).with_name("2026-12-04_学习算例结果.json")
out.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("六组教学算例已复算，结果：" + str(out))
