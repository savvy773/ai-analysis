"""HTML 리포트와 터미널 표가 함께 쓰는 열 정의와 색 규칙."""
from . import data as d

# (헤더, 값 키) — 왼쪽일수록 중요
METRICS = [("Cost", "cost"), ("Time", "time"), ("Intelligence", "score"), ("Terminal", "tb"), ("Agentic", "agentic"), ("No-Halluc", "no_halluc"), ("3D", "threed")]
METRIC_HELP = {
    "cost": (
        "Cost per benchmark task (USD, avg)\n"
        "Total API cost to solve one Intelligence Index task, including input, output, and reasoning tokens.\n"
        "Not the per-1M token price (see In/1M & Out/1M in details).\n"
        "Lower is better."
    ),
    "time": (
        "Time per benchmark task (seconds)\n"
        "Total end-to-end time to finish one Intelligence Index task, including thinking time (fallback: median response time).\n"
        "Lower is better."
    ),
    "score": (
        "Intelligence Index (Artificial Analysis)\n"
        "Composite benchmark score covering reasoning, coding, math, and knowledge.\n"
        "Higher is better. Green starts at 50+."
    ),
    "tb": (
        "Terminal-Bench Score\n"
        "Success rate on real CLI / terminal engineering tasks. Uses one common version across all models.\n"
        "Higher is better. Green starts at 60+."
    ),
    "agentic": (
        "LiveBench Agentic Score\n"
        "Multi-step repo/coding task score (2.0: Long Agentic; v1: Agentic Coding).\n"
        "Model-level scores may be shared across effort levels.\n"
        "Higher is better. Green starts at 80+."
    ),
    "threed": (
        "DesignArena 3D Elo\n"
        "Blind human-voted Elo rating for 3D scene and WebGL/Three.js generation.\n"
        "Model-level scores may be shared across effort levels.\n"
        "Higher is better. Green starts at 1400+."
    ),
    "no_halluc": (
        "Omniscience Non-Hallucination (Artificial Analysis)\n"
        "Rate at which the model abstains instead of hallucinating on questions it does not know (0–100).\n"
        "Higher is better. Green starts at 70+."
    ),
}
HEAD = ["#", "Model", *(h for h, _ in METRICS)]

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
