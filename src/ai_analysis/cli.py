"""명령행 진입점: 기본은 HTML 리포트를 갱신해 브라우저로 열고, --print/--markdown이면 터미널에 표를 출력한다."""
import argparse
import re
import sys

from rich import box
from rich.console import Console
from rich.table import Table

from . import data as d
from . import style as st

USAGE = """Artificial Analysis · LiveBench 데이터로 AI 모델의 비용·시간·코딩 성능을 비교한다.

  ai-analysis                        # 루트의 report.html을 갱신하고 브라우저로 연다
  ai-analysis --maker claude --sort tb   # 브라우저에서 처음 보일 탭과 정렬
  ai-analysis --print --maker google --top 10
  ai-analysis --markdown --sort tb
"""


def render_markdown(rows: list[d.Model]) -> str:
    lines = ["| " + " | ".join(st.HEAD) + " |", "|" + "---|" * len(st.HEAD)]
    for i, m in enumerate(rows, 1):
        v = d.cells(m)
        lines.append("| " + " | ".join([str(i), m.name, *(v[k] for _, k in st.TABLE_METRICS)]) + " |")
    return "\n".join(lines)


def render_table(rows: list[d.Model], title: str) -> Table:
    tier = st.tiers(rows)
    table = Table(title=title, box=box.ROUNDED, header_style="bold #c0caf5", border_style="#3b4261")
    for c, h in enumerate(st.HEAD):
        table.add_column(h, justify="left" if c == 1 else "right", no_wrap=True)
    for i, m in enumerate(rows, 1):
        v = d.cells(m)
        color = st.MAKER_COLOR.get(m.creator)
        row = [f"[{st.MISSING}]{i}[/]", f"[{color}]{m.name}[/]" if color else m.name]
        for _, k in st.TABLE_METRICS:
            style, is_best = st.cell_style(k, m.get(k), tier)
            if k == "cost" and not is_best:
                style = f"bold {style}".strip()
            text = v[k]
            row.append(f"[{style}]{text}[/]" if style else text)
        table.add_row(*row)
    table.caption = f"[{st.BEST}]best[/]  [{st.GOOD}]top 30%[/]  [{st.POOR}]bottom 30%[/]  · Agentic = LiveBench · 3D = DesignArena 3D Elo"
    return table


def print_table(args, rows: list[d.Model], title: str) -> None:
    if args.markdown:
        print(f"{title} (source: {d.URL})\n\n{render_markdown(rows)}")
        return
    table = render_table(rows, title)
    console = Console()
    # 좁은 창이나 파이프 출력에서도 열이 잘리지 않도록 표 본래 폭을 보장
    need = Console(width=1000).measure(table).maximum
    if console.width < need:
        console = Console(width=need)
    console.print(table)
    console.print(f"[dim]source: {d.URL}[/]")


def warn(models: list[d.Model]) -> None:
    for message in d.coverage_warnings(models):
        print(f"Warning: {message}", file=sys.stderr)


def open_report(args) -> int:
    import webbrowser
    from pathlib import Path

    from . import web

    try:
        models, fetched_at, lb_date = d.load(args.html, refresh=args.refresh)
    except (OSError, ValueError) as e:
        print(f"불러오지 못했습니다: {e}", file=sys.stderr)
        return 1
    view = {"maker": args.maker, "sort": args.sort, "top": args.top, "q": args.filter or "",
            "min": args.min, "terminalMin": args.min_terminal, "agenticMin": args.min_agentic,
            "fcodeMin": getattr(args, "min_fcode", 0.0),
            "threedMin": getattr(args, "min_3d", 0.0), "noHallucMin": getattr(args, "min_no_halluc", 0.0),
            "released": args.released}
    view["explicit"] = [key for flag, key in (("--maker", "maker"), ("--sort", "sort"),
                        ("--top", "top"), ("--filter", "q"), ("--min", "min"),
                        ("--min-terminal", "terminalMin"), ("--min-agentic", "agenticMin"),
                        ("--min-fcode", "fcodeMin"), ("--min-3d", "threedMin"), ("--min-no-halluc", "noHallucMin"), ("--released", "released"))
                        if any(arg == flag or arg.startswith(flag + "=") for arg in sys.argv[1:])]
    path = Path(args.out).resolve() if args.out else web.REPORT_PATH
    try:
        web.write(path, models, fetched_at, lb_date, view)
    except OSError as e:
        print(f"리포트를 저장하지 못했습니다 ({path}): {e}", file=sys.stderr)
        return 1
    warn(models)
    print(f"HTML 리포트: {path}")
    if not args.out:
        webbrowser.open(path.as_uri())
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=USAGE, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--maker", choices=d.MAKERS, default="all", help="처음 보일 제조사 탭 (기본 all)")
    ap.add_argument("--sort", choices=d.SORTS, default="cost", help="정렬 기준 (기본 cost=작업당 비용)")
    ap.add_argument("--top", type=int, default=20, help="점수 상위 N개만 표시 (기본 20, 0=전부)")
    ap.add_argument("--min", type=float, choices=[0, 40, 45, 50, 55, 60], default=40.0, help="Minimum Intelligence (default 40; 0=Any)")
    ap.add_argument("--min-terminal", type=float, choices=[0, 40, 45, 50, 55, 60], default=0.0, help="Minimum Terminal percentage, AND with --min (default 0)")
    ap.add_argument("--min-agentic", type=float, choices=[0, 70, 75, 80], default=0.0, help="Minimum Agentic, AND with the other minimums (default 0)")
    ap.add_argument("--min-fcode", type=float, choices=[0, 30, 35, 40, 45, 50], default=0.0, help="Minimum FrontierCode percentage, AND with the other minimums (default 0)")
    ap.add_argument("--min-3d", type=float, choices=[0, 1200, 1300, 1400, 1500], default=0.0, help="Minimum DesignArena 3D Elo, AND with the other minimums (default 0)")
    ap.add_argument("--min-no-halluc", type=float, choices=[0, 40, 50, 60, 70, 80], default=0.0, help="Minimum Non-Hallucination percentage, AND with the other minimums (default 0)")
    ap.add_argument("--released", choices=d.RELEASED, default="latest", help="latest = each brand's two newest versions (default), prev = latest plus the generation right before, 6/12 = last N months, all = no limit")
    ap.add_argument("--filter", help="모델명/제작사 정규식 필터 (예: 'opus|sol')")
    ap.add_argument("--refresh", action="store_true", default=True, help="Fetch current source data (default)")
    ap.add_argument("--cached", dest="refresh", action="store_false", help="Use cached data while valid")
    ap.add_argument("--from-html", dest="html", help="URL 대신 저장된 Artificial Analysis 페이지 사용")
    ap.add_argument("--out", help="HTML 리포트 저장 경로 (기본 프로젝트 루트의 report.html, 지정하면 브라우저를 열지 않음)")
    ap.add_argument("--print", action="store_true", help="브라우저 대신 터미널에 표 출력")
    ap.add_argument("--markdown", action="store_true", help="마크다운 표로 출력")
    args = ap.parse_args()
    if args.top < 0:
        ap.error("Top must be non-negative; use 0 for all models.")
    if args.filter:
        try:
            re.compile(args.filter, re.IGNORECASE)
        except re.error as e:
            ap.error(f"검색 정규식이 올바르지 않습니다: {e}")
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]

    if not (args.print or args.markdown):
        return open_report(args)

    try:
        models, _, _ = d.load(args.html, refresh=args.refresh)
    except (OSError, ValueError) as e:
        print(f"불러오지 못했습니다: {e}", file=sys.stderr)
        return 1
    warn(models)
    rows = d.select(models, args.maker, args.top, args.min, args.filter, args.sort,
                    min_terminal=args.min_terminal, min_agentic=args.min_agentic,
                    min_3d=args.min_3d, min_no_halluc=args.min_no_halluc, min_fcode=args.min_fcode, released=args.released)
    scope = f"top {args.top}" if args.top else "all"
    if args.min:
        scope += f" · score ≥ {args.min:.1f}"
    if args.min_terminal:
        scope += f" · Terminal ≥ {args.min_terminal:.1f}"
    if args.min_agentic:
        scope += f" · Agentic ≥ {args.min_agentic:.1f}"
    if args.min_fcode:
        scope += f" · FrontierCode ≥ {args.min_fcode:.0f}"
    if args.min_3d:
        scope += f" · 3D ≥ {args.min_3d:.0f}"
    if args.min_no_halluc:
        scope += f" · No-Halluc ≥ {args.min_no_halluc:.0f}"
    title = f"{d.MAKERS[args.maker][0]} · {scope} by score · sort: {args.sort} · {len(rows)} models"
    print_table(args, rows, title)
    return 0
