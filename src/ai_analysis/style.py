"""HTML 리포트와 터미널 표가 함께 쓰는 열 정의와 색 규칙."""
from . import data as d

# (헤더, 값 키) — 왼쪽일수록 중요
METRICS = [("Cost", "cost"), ("Time", "time"), ("Intelligence", "score"), ("Terminal", "tb"), ("FrontierCode", "fcode"), ("Agentic", "agentic"), ("AutomationBench", "autobench"), ("No-Halluc", "no_halluc"), ("3D", "threed")]
# 처음에는 숨기는 열: 리포트의 Columns에서 켠다. 터미널 표에는 넣지 않는다
OPTIONAL = {"autobench"}
TABLE_METRICS = [(h, k) for h, k in METRICS if k not in OPTIONAL]
# 헤더 설명: 어느 쪽이 좋은지 → 무엇을 재는지 → 출처
METRIC_HELP = {
    "cost": (
        "Lower is better.\n"
        "Average API cost to finish one test task (not the per-token price).\n"
        "Source: Artificial Analysis"
    ),
    "time": (
        "Lower is better.\n"
        "Average time to finish one test task, thinking included.\n"
        "Source: Artificial Analysis"
    ),
    "score": (
        "Higher is better.\n"
        "Overall score for reasoning, coding, math, and knowledge.\n"
        "Source: Artificial Analysis · green from 50"
    ),
    "tb": (
        "Higher is better.\n"
        "Share of real command-line tasks it completed (%).\n"
        "Source: Terminal-Bench · green from 60"
    ),
    "fcode": (
        "Higher is better.\n"
        "Editing several files in real repositories: would the maintainer accept the change? (%).\n"
        "Source: FrontierCode, run by Artificial Analysis · green from 45"
    ),
    "agentic": (
        "Higher is better.\n"
        "How well it handles multi-step coding work.\n"
        "Source: LiveBench · green from 80 · one score per model; hover a score to see the effort it was measured at"
    ),
    "autobench": (
        "Higher is better.\n"
        "How much of a job it finishes in simulated business apps without breaking the rules (%). Not a coding test.\n"
        "Source: AutomationBench, run by Artificial Analysis · green from 80"
    ),
    "threed": (
        "Higher is better.\n"
        "Rating from people voting blind between 3D scenes made by two models.\n"
        "Source: DesignArena · green from 1400 · may be one score for all efforts"
    ),
    "no_halluc": (
        "Higher is better.\n"
        "When it doesn't know the answer, how often it says so instead of making one up (%).\n"
        "Source: Artificial Analysis · green from 70"
    ),
}
HEAD = ["#", "Model", *(h for h, _ in TABLE_METRICS)]

# 어두운 배경에서 눈이 덜 피로한 톤
MAKER_COLOR = {"Anthropic": "#d29a80", "OpenAI": "#78b99e", "Google": "#8caad9"}
BEST = "bold #7ee787"   # 열 최고 값 (★)
GOOD = "#b5e8b0"        # 상위 30%
POOR = "#8b949e"        # 하위 30% (흐리게)
MISSING = "#6e7681"     # 값 없음


def tiers(rows: list[d.Model]) -> dict[str, tuple[float, float, float]]:
    """열마다 (최고 값, 상위 30% 경계, 하위 30% 경계). 좋은 쪽 기준으로 정렬한 값에서 뽑는다."""
    out = {}
    for _, key in METRICS:
        _, high = d.SORTS[key]
        vals = sorted((m.get(key) for m in rows if m.get(key) is not None), reverse=high)
        if vals:
            n = len(vals)
            out[key] = (vals[0], vals[max(0, n * 3 // 10 - 1)], vals[min(n - 1, n - n * 3 // 10)])
    return out


def cell_style(key: str, value, tier: dict) -> tuple[str, bool]:
    """(스타일, 최고 값 여부)."""
    if value is None:
        return MISSING, False
    if key not in tier:
        return "", False
    best, good, poor = tier[key]
    _, high = d.SORTS[key]
    better = (lambda a, b: a >= b) if high else (lambda a, b: a <= b)
    if value == best:
        return BEST, True
    if better(value, good):
        return GOOD, False
    if not better(value, poor) or value == poor:
        return POOR, False
    return "", False
