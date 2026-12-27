"""모든 모델 데이터를 담은 단일 HTML 리포트. 필터·정렬·검색은 브라우저에서 처리한다."""
import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

from . import data as d
from . import style as st

# 기본 저장 위치: 프로젝트 루트
REPORT_PATH = d.PROJECT_ROOT / "report.html"


def build(models: list[d.Model], fetched_at: datetime, lb_date: str | None, view: dict | None = None) -> str:
    payload = {
        "view": view or {},
        "models": [asdict(m) for m in models],
        "makers": {k: list(v) for k, v in d.MAKERS.items()},
        "named": sorted(d.NAMED_CREATORS),
        "newDays": d.NEW_MODEL_DAYS,
        "colors": st.MAKER_COLOR,
        "metrics": [{"head": h, "key": k, "high": d.SORTS[k][1], "help": st.METRIC_HELP[k], "optional": k in st.OPTIONAL} for h, k in st.METRICS],
        "fetched": fetched_at.astimezone().strftime("%y%m%d %H:%M"),
        "lbDate": lb_date,
        "has3d": any(m.threed is not None for m in models),
        "warnings": d.coverage_warnings(models),
        "sources": {
            "aa": urljoin(d.URL, "/"),
            "lb": urljoin(d.LB_URL, "/"),
            "threed": urljoin(d.DESIGN_3D_URL, "/"),
            "arena": "https://lmarena.ai/leaderboard",
            "swe": "https://www.swebench.com/",
        },
    }
    data = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
    return TEMPLATE.replace("/*DATA*/null", data)


def write(path: Path, models: list[d.Model], fetched_at: datetime, lb_date: str | None,
          view: dict | None = None) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build(models, fetched_at, lb_date, view), encoding="utf-8")
    return path


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Model Comparison</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 256 256'%3E%3Cdefs%3E%3ClinearGradient id='b' x2='1' y2='1'%3E%3Cstop stop-color='%23292e4b'/%3E%3Cstop offset='1' stop-color='%23141827'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect x='8' y='8' width='240' height='240' rx='54' fill='url(%23b)'/%3E%3Crect x='10' y='10' width='236' height='236' rx='52' fill='none' stroke='%2359638c' stroke-width='3'/%3E%3Crect x='49' y='129' width='38' height='70' rx='10' fill='%237aa2f7'/%3E%3Crect x='109' y='95' width='38' height='104' rx='10' fill='%235fd3a5'/%3E%3Crect x='169' y='112' width='38' height='87' rx='10' fill='%23b8a0ef'/%3E%3Cpath d='M68 100 128 61 188 82' fill='none' stroke='%23edf2ff' stroke-width='9' stroke-linecap='round' stroke-linejoin='round'/%3E%3Ccircle cx='68' cy='100' r='8' fill='%23edf2ff'/%3E%3Ccircle cx='128' cy='61' r='8' fill='%23edf2ff'/%3E%3Ccircle cx='188' cy='82' r='8' fill='%23edf2ff'/%3E%3C/svg%3E">
<style>
:root {
  color-scheme: light dark;
  --bg: #f6f6f8; --panel: #ffffff; --panel-2: #fafafb; --text: #18181b; --muted: #6a6a75;
  --line: rgba(24, 24, 27, .08); --line-strong: rgba(24, 24, 27, .16);
  --accent: #5b5bd6; --accent-soft: rgba(91, 91, 214, .10); --sel-bg: rgba(91, 91, 214, .15);
  --best: #15803d; --best-bg: #e3f6ea; --good: #2f7d52; --poor: #85858f;
  --row-hover: #f1f1f4; --chip: #f0f0f3; --brand-bg: #f0f0f3;
  --shadow: 0 1px 2px rgba(24, 24, 27, .05); --favorite-accent: #d97706;
  --maker-Anthropic: #b0532f; --maker-OpenAI: #0f7a5a; --maker-Google: #2563c9; --maker-fade: #85858f;
  --fam-fable: #be3a72; --fam-opus: #b8501f; --fam-sonnet: #8a6700; --fam-haiku: #80604a;
  --fam-astra: #0a7d6c; --fam-sol: #5a7600; --fam-terra: #1f7a3a; --fam-luna: #5a7567;
  --fam-neon: #0274ab; --fam-carbon: #2f55d4; --fam-hydrogen: #666bb0; --fam-helium: #087f8c;
  --eff-none: #85858f; --eff-low: #6a6a75; --eff-medium: #0f766e; --eff-high: #0369a1; --eff-xhigh: #8b3fc7; --eff-max: #a15c07;
  --chevron: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 12' fill='none'%3E%3Cpath d='m2.5 4.5 3.5 3.5 3.5-3.5' stroke='%236a6a75' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E"); --time: #0f766e; --sort: #a15c07;
  --hi-1-fg: #3b8257; --hi-2-fg: #2b754a; --hi-3-fg: #1d683e; --hi-4-fg: #135832;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0b0b0e; --panel: #131317; --panel-2: #19191f; --text: #ededf0; --muted: #9a9aa6;
    --line: rgba(255, 255, 255, .07); --line-strong: rgba(255, 255, 255, .15);
    --accent: #8f93ff; --accent-soft: rgba(143, 147, 255, .15); --sel-bg: rgba(143, 147, 255, .24);
    --best: #4ade80; --best-bg: rgba(74, 222, 128, .13); --good: #7fcf9f; --poor: #777783;
    --row-hover: #1f1f26; --chip: #1e1e25; --brand-bg: #19191f;
    --shadow: 0 1px 2px rgba(0, 0, 0, .4); --favorite-accent: #fbbf24;
    --maker-Anthropic: #e89b78; --maker-OpenAI: #5fcba5; --maker-Google: #7fb0ff; --maker-fade: #777783;
    --fam-fable: #f48fb5; --fam-opus: #f59a68; --fam-sonnet: #e8c75f; --fam-haiku: #c9a68e;
    --fam-astra: #5fdcc0; --fam-sol: #bfdb5e; --fam-terra: #5cbf70; --fam-luna: #b9d3c4;
    --fam-neon: #5cc8ff; --fam-carbon: #7a9dff; --fam-hydrogen: #b3bcf0; --fam-helium: #48d3d9;
    --eff-none: #777783; --eff-low: #a5a5b0; --eff-medium: #5ecfc0; --eff-high: #6cbcf5; --eff-xhigh: #c79bff; --eff-max: #f3c25b;
    --chevron: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 12' fill='none'%3E%3Cpath d='m2.5 4.5 3.5 3.5 3.5-3.5' stroke='%239a9aa6' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E"); --time: #5ecfc0; --sort: #f3c25b;
    --hi-1-fg: #7cc79a; --hi-2-fg: #6fd69b; --hi-3-fg: #5fe39c; --hi-4-fg: #4ff09e;
  }
}
* { box-sizing: border-box; }
@supports not selector(::-webkit-scrollbar) {
  * { scrollbar-width: thin; scrollbar-color: var(--line-strong) transparent; }
}
html { scrollbar-gutter: stable; }
main { overflow-anchor: none; }
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(100, 116, 139, .28); border-radius: 999px; }
::-webkit-scrollbar-thumb:hover { background: rgba(100, 116, 139, .52); }
::-webkit-scrollbar-button, ::-webkit-scrollbar-corner { display: none; background: transparent; }
@media (prefers-color-scheme: dark) {
  ::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, .22); }
  ::-webkit-scrollbar-thumb:hover { background: rgba(148, 163, 184, .45); }
}
button, input, select { accent-color: var(--accent); transition: background .12s ease, border-color .12s ease, color .12s ease, box-shadow .12s ease; }
button:focus-visible, input:focus-visible, select:focus-visible, tr:focus-visible, a:focus-visible {
  outline: 2px solid var(--accent); outline-offset: 2px; }
body { margin: 0; background: var(--bg); color: var(--text); -webkit-font-smoothing: antialiased;
  font: 13px/1.45 "Pretendard Variable", Pretendard, Inter, system-ui, -apple-system, "Segoe UI", "Noto Sans KR", sans-serif; }
main { max-width: 1120px; margin: 0 auto; padding: 14px 20px 20px; }
.brand { display: inline-flex; align-items: center; gap: 5px; font-size: 13.5px; font-weight: 700; letter-spacing: -.02em; line-height: 1; margin: 0; white-space: nowrap; }
.brand-mark { width: 20px; height: 20px; flex: none; display: block; }
.brand-sub { font-weight: 500; color: var(--muted); margin-left: -3px; }
.report-header { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; min-height: 28px; margin-bottom: 6px; }
.header-actions { display: flex; align-items: center; gap: 5px; margin-left: auto; font-size: 12px; flex-shrink: 0; }
.header-actions #q { flex: 0 1 190px; width: 190px; min-width: 96px; }
.header-actions #q, .header-actions .quiet-button, .toolbar-top .quiet-button { height: 26px; padding: 0 9px; border-radius: 7px; font-size: 11.5px; }
.has-menu { display: inline-flex; align-items: center; gap: 5px; }
.has-menu::after { content: ""; width: 9px; height: 9px; background: var(--chevron) center / contain no-repeat; }
.presets-menu, .cols-menu { position: relative; }
.cols-trigger.has-hidden { color: var(--accent); border-color: color-mix(in srgb, var(--accent) 45%, var(--line)); }
.presets-popover, .cols-popover { position: absolute; top: calc(100% + 6px); right: 0; z-index: 35; width: 270px; padding: 8px;
  background: var(--panel); border: 1px solid var(--line-strong); border-radius: 10px; box-shadow: var(--shadow); }
.cols-popover { width: 232px; }
.cols-popover .col-filter-checks { max-height: min(60vh, 320px); }
.col-order-item { display: flex; align-items: center; gap: 5px; padding: 3px 4px; border-radius: 6px; border: 1px solid transparent; }
.col-order-item:hover { background: var(--row-hover); }
.col-order-item.dragging { opacity: .45; }
.col-order-item.drop-before { border-top-color: var(--accent); }
.col-order-item.drop-after { border-bottom-color: var(--accent); }
.drag-handle { cursor: grab; color: var(--muted); font-size: 12px; line-height: 1; padding: 2px 3px; user-select: none; letter-spacing: -1px; }
.drag-handle:active { cursor: grabbing; }
.col-order-label { flex: 1; min-width: 0; display: flex; align-items: center; gap: 6px; cursor: pointer; font-size: 12px; }
.col-order-label input { flex: none; min-width: 0; width: 14px; height: 14px; margin: 0; }
.col-move-btns { display: inline-flex; gap: 1px; flex: none; }
.col-move-btn { width: 18px; height: 18px; padding: 0; border: 0; border-radius: 4px; background: transparent; color: var(--muted); cursor: pointer; font-size: 11px; line-height: 1; }
.col-move-btn:hover:not(:disabled) { background: var(--accent-soft); color: var(--accent); }
.col-move-btn:disabled { opacity: .25; cursor: default; }
.presets-popover[hidden], .cols-popover[hidden] { display: none; }
.hidden-head { display: flex; align-items: center; justify-content: space-between; gap: 6px; margin-bottom: 6px; padding-bottom: 6px; border-bottom: 1px solid var(--line); }
.hidden-head strong { font-size: 12px; font-weight: 600; }
.hidden-head .quiet-button { height: 22px; padding: 0 7px; font-size: 11px; border-radius: 6px; }
.hidden-panel { display: flex; align-items: flex-start; gap: 10px; margin-top: 6px; padding: 4px 10px; font-size: 10.5px; line-height: 18px; background: var(--panel); border: 1px solid var(--line); border-radius: 8px; }
.hidden-panel[hidden] { display: none; }
.hidden-panel h2 { flex: none; margin: 0; font-size: inherit; font-weight: 600; color: var(--muted); }
.hidden-list { flex: 1; min-width: 0; display: flex; flex-wrap: wrap; gap: 2px 14px; max-height: 58px; overflow: auto; }
.hidden-group { display: inline-flex; align-items: center; gap: 3px; white-space: nowrap; }
.hidden-panel button { height: 18px; padding: 0 3px; border: 0; border-radius: 4px; background: none; font: inherit; color: var(--muted); cursor: pointer; }
.hidden-panel button:hover { background: var(--accent-soft); color: var(--accent); }
.hidden-panel .effort { margin: 0; font-size: 10px; line-height: 14px; }
.hidden-panel button:hover .effort { border-color: currentColor; }
.hide-btn { width: 20px; height: 20px; padding: 0; border: 0; border-radius: 5px; background: transparent; color: var(--muted); opacity: .45; cursor: pointer; font-size: 13px; line-height: 1; vertical-align: middle; }
tr:hover .hide-btn, .hide-btn:focus-visible { opacity: 1; }
.hide-btn:hover { background: rgba(244, 63, 94, .14); color: #fb7185; opacity: 1; }
.detail-actions { margin-left: auto; display: inline-flex; align-items: center; gap: 6px; }
.detail .detail-main { height: 22px; padding: 0 8px; font-size: 11px; font-weight: 500; border-radius: 999px; border: 1px solid var(--line); background: transparent; color: var(--muted); cursor: pointer; }
.detail .detail-main:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }
.detail .detail-main.is-main { border-color: var(--accent); color: var(--accent); background: var(--accent-soft); font-weight: 600; }
.detail .detail-hide { height: 22px; padding: 0 8px; font-size: 11px; border-radius: 999px; border: 1px solid var(--line); background: transparent; color: var(--muted); cursor: pointer; }
.detail .detail-hide:hover { border-color: rgba(244, 63, 94, .4); color: #fb7185; background: rgba(244, 63, 94, .10); }
.main-badge { display: inline-flex; align-items: center; justify-content: center; margin-left: 5px; width: 15px; height: 15px; border-radius: 4px; font-size: 9.5px; font-weight: 700; line-height: 1; vertical-align: 1px; color: var(--row-maker, var(--accent)); background: color-mix(in srgb, var(--row-maker, var(--accent)) 16%, transparent); border: 1px solid color-mix(in srgb, var(--row-maker, var(--accent)) 45%, transparent); }
.main-pin { display: inline-flex; align-items: center; justify-content: center; width: 17px; height: 17px; padding: 0; border-radius: 4px; font-size: 9.5px; font-weight: 700; line-height: 1; cursor: pointer; border: 1px solid transparent; background: transparent; color: var(--muted); opacity: 0; transition: opacity .12s ease, background .12s ease, border-color .12s ease, color .12s ease; }
tr:hover .main-pin, .main-pin:focus-visible { opacity: .65; }
.main-pin:hover { opacity: 1; color: var(--row-maker, var(--accent)); background: color-mix(in srgb, var(--row-maker, var(--accent)) 12%, transparent); border-color: color-mix(in srgb, var(--row-maker, var(--accent)) 35%, transparent); }
.main-pin.active { opacity: 1; color: var(--row-maker, var(--accent)); background: color-mix(in srgb, var(--row-maker, var(--accent)) 18%, transparent); border-color: color-mix(in srgb, var(--row-maker, var(--accent)) 48%, transparent); }
.compare-actions { display: inline-flex; align-items: center; gap: 6px; }
.preset-form { display: flex; gap: 5px; margin-bottom: 7px; }
.preset-form input { flex: 1; min-width: 0; height: 26px; padding: 2px 8px; font-size: 12px; border-radius: 7px; }
.preset-form .quiet-button { height: 26px; padding: 0 9px; font-size: 11.5px; border-radius: 7px; flex: none; }
.preset-list { display: flex; flex-direction: column; gap: 3px; max-height: 240px; overflow: auto; }
.preset-item { display: flex; align-items: center; gap: 4px; padding: 3px 4px; border-radius: 7px; }
.preset-item:hover { background: var(--row-hover); }
.preset-item.active { background: var(--accent-soft); }
.preset-apply { flex: 1; min-width: 0; text-align: left; border: 0; background: none; padding: 2px 4px; font: inherit; color: var(--text); cursor: pointer; }
.preset-apply strong { display: block; font-size: 12px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.preset-apply small { display: block; font-size: 10.5px; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.preset-icon-btn { flex: none; width: 22px; height: 22px; padding: 0; border: 0; border-radius: 5px; background: transparent; color: var(--muted); cursor: pointer; font-size: 12px; }
.preset-icon-btn:hover { background: var(--accent-soft); color: var(--accent); }
.preset-icon-btn.del:hover { background: rgba(229, 115, 115, .14); color: #e57373; }
.preset-empty { padding: 8px 4px; text-align: center; font-size: 11.5px; color: var(--muted); }
.preset-tag { display: inline-block; margin-left: 5px; padding: 0 4px; border-radius: 4px; font-size: 9.5px; font-weight: 500; color: var(--muted); background: var(--chip); vertical-align: 1px; }
.preset-footer { margin-top: 7px; padding-top: 7px; border-top: 1px solid var(--line); }
.preset-footer .quiet-button { width: 100%; height: 26px; padding: 0 8px; font-size: 11.5px; border-radius: 7px; }
.report-footer { margin-top: 10px; padding-top: 8px; min-height: 26px; border-top: 1px solid var(--line); }
.report-footer .sub { margin: 0; text-align: center; font-size: 11px; line-height: 1.3; }
.sub { color: var(--muted); font-size: 11.5px; margin: 0 0 6px; }
.toolbar-top { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; min-height: 26px; margin-bottom: 6px; font-size: 11.5px; }
@media (min-width: 721px) {
  .report-header { flex-wrap: nowrap; }
}
.report-header .tabs { font-size: 11px; padding: 2px; gap: 1px; min-height: 24px; border-radius: 7px; }
.report-header .tabs button { padding: 2px 6px; border-radius: 5px; line-height: 1.35; }
.report-header .tabs .dot { width: 5px; height: 5px; margin-right: 3px; vertical-align: 1px; }
.maker-controls { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
.tabs.is-multi button[data-k]:not([data-k="all"]):not(.on) { opacity: .48; }
.tabs.is-multi button[data-k]:not([data-k="all"]):not(.on):hover { opacity: .82; }
.maker-toggle { gap: 4px; font-size: 11px; font-weight: 500; color: var(--muted); padding: 0 2px; }
.maker-toggle:hover { color: var(--text); }
.maker-toggle input { width: 24px; height: 14px; padding: 2px; border: 1px solid var(--line-strong); }
.maker-toggle input::before { width: 8px; height: 8px; }
.maker-toggle input:checked { border-color: var(--accent); }
.maker-toggle input:checked::before { transform: translateX(10px); }
.maker-toggle input:checked + span { color: var(--accent); font-weight: 600; }
.toolbar-right { display: flex; flex: 1 1 0; align-items: center; justify-content: flex-end; gap: 8px; min-width: 0; }
.toolbar-right .quiet-button { flex: none; white-space: nowrap; }
#multi-sort:checked { background: var(--sort); border-color: var(--sort); }
#multi-sort:checked + span { color: var(--sort); }
.controls { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 8px; }
.tabs { display: flex; gap: 2px; background: var(--chip); padding: 3px; border-radius: 9px; border: 1px solid var(--line); flex-wrap: wrap; }
.tabs button { border: 0; background: transparent; color: var(--muted); padding: 5px 9px;
  border-radius: 7px; font: inherit; font-weight: 600; cursor: pointer; }
.tabs button:hover:not(.on) { color: var(--text); }
.tabs button.on { background: var(--accent-soft); color: var(--text); font-weight: 600;
  box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--accent) 45%, transparent); }
.tabs .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
input, select { font: inherit; color: var(--text); background: var(--panel); border: 1px solid var(--line);
  border-radius: 8px; padding: 6px 10px; }
input:hover, select:hover { border-color: var(--line-strong); }
input:focus, select:focus { border-color: var(--accent); outline: none; box-shadow: 0 0 0 3px var(--accent-soft); }
input { flex: 1; min-width: 160px; }
#q { flex: 0 1 180px; width: 180px; min-width: 140px; }
.score-filter { position: relative; display: inline-flex; align-items: center; height: 26px; padding-left: 9px;
  background: var(--panel); border: 1px solid var(--line); border-radius: 7px; transition: border-color .12s ease; }
.score-filter:hover { border-color: var(--line-strong); }
.score-filter:focus-within { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent-soft); }
.score-filter > label { color: var(--muted); cursor: pointer; }
.score-filter select { appearance: none; height: 24px; padding: 0 21px 0 6px; border: 0; font-weight: 600; cursor: pointer;
  background: var(--chevron) right 8px center / 9px no-repeat; }
.score-filter select:focus { box-shadow: none; }
.score-filter select option { background: var(--panel); color: var(--text); }
#clear-filters { min-width: 78px; font-variant-numeric: tabular-nums; }
#clear-filters:not(:disabled), #jump-compare { color: var(--accent); background: var(--accent-soft); border-color: transparent; }
#clear-filters:disabled { opacity: .55; }
.quiet-button { border: 1px solid var(--line); border-radius: 8px; padding: 5px 10px;
  font: inherit; font-weight: 500; color: var(--text); background: var(--panel); cursor: pointer; }
.quiet-button:hover:not(:disabled) { background: var(--row-hover); border-color: var(--accent); color: var(--accent); }
.quiet-button:disabled { opacity: .4; cursor: default; }
.settings-toast { position: fixed; bottom: 18px; right: 18px; z-index: 5; padding: 10px 14px;
  border: 1px solid var(--line-strong); border-radius: 10px; color: var(--text); background: var(--panel); box-shadow: var(--shadow); }
.settings-toast:empty { display: none; }
.quiet-button.feedback-success { color: var(--best); background: var(--best-bg);
  border-color: var(--best); box-shadow: 0 0 0 3px color-mix(in srgb, var(--best) 18%, transparent);
  animation: settings-feedback .22s ease-out; }
.quiet-button.feedback-error, .settings-toast.feedback-error { border-color: #e57373; color: #c44343; }
@keyframes settings-feedback { from { transform: scale(.94); } to { transform: scale(1); } }
@media (prefers-reduced-motion: reduce) { .quiet-button.feedback-success { animation: none; } * { transition: none !important; } }
.toggle { display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; cursor: pointer; }
.toggle input { appearance: none; flex: none; min-width: 0; width: 28px; height: 17px; margin: 0;
  padding: 2px; border-radius: 12px; background: var(--line); cursor: pointer; }
.toggle input::before { content: ""; display: block; width: 11px; height: 11px; border-radius: 50%;
  background: var(--muted); transition: transform .15s; }
.toggle input:checked { background: var(--accent); }
.toggle input:checked::before { transform: translateX(10px); background: var(--panel); }
#sort-order { color: var(--sort); font-weight: 600; flex: 0 1 auto; max-width: 220px; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.compare-heading { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
#result-count { color: var(--muted); white-space: nowrap; font-variant-numeric: tabular-nums; }
#jump-compare { font-variant-numeric: tabular-nums; }
.comparison .sub { margin: 4px 0 8px; }
.compare-check {
  -webkit-appearance: none; appearance: none; min-width: 0; width: 15px; height: 15px; margin: 0; padding: 0;
  vertical-align: middle; cursor: pointer; border-radius: 4.5px;
  border: 1.5px solid var(--line-strong); background: transparent;
  display: inline-grid; place-content: center;
  transition: background .14s ease, border-color .14s ease, box-shadow .14s ease, transform .1s ease;
}
.compare-check:hover:not(:disabled) { border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-soft); }
.compare-check:checked {
  background-color: var(--accent); border-color: var(--accent);
  background-repeat: no-repeat; background-position: center; background-size: 10px 10px;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 12' fill='none'%3E%3Cpath d='M2.3 6.3 4.8 8.8 9.7 3.4' stroke='%23ffffff' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
}
.compare-check:active:not(:disabled) { transform: scale(.92); }
.compare-check:disabled { opacity: .28; cursor: not-allowed; }
.favorite-check {
  -webkit-appearance: none; appearance: none; min-width: 0; width: 17px; height: 17px; margin: 0; padding: 0;
  vertical-align: middle; cursor: pointer; border: 0; border-radius: 5px; background: transparent;
  background-repeat: no-repeat; background-position: center; background-size: 15px 15px;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20' fill='none'%3E%3Cpath d='M10 2.6l2.24 4.54 5.01.73-3.62 3.53.85 4.99L10 14.03l-4.48 2.36.85-4.99-3.62-3.53 5.01-.73L10 2.6z' stroke='%2364748b' stroke-opacity='.55' stroke-width='1.5' stroke-linejoin='round'/%3E%3C/svg%3E");
  transition: transform .12s ease, background-color .14s ease, filter .14s ease;
}
.favorite-check:hover { background-color: color-mix(in srgb, var(--favorite-accent) 14%, transparent); transform: scale(1.08); }
.favorite-check:checked {
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M10 2.4l2.31 4.68 5.17.75-3.74 3.65.88 5.15L10 14.2l-4.62 2.43.88-5.15-3.74-3.65 5.17-.75L10 2.4z' fill='%23fbbf24'/%3E%3C/svg%3E");
  filter: drop-shadow(0 0 4px rgba(251, 191, 36, .32));
}
.favorite-check:active { transform: scale(.9); }
.leaderboard th.favorite-heading { text-transform: none; }
.leaderboard { max-height: 520px; overflow: auto; scrollbar-gutter: stable; overflow-anchor: none; contain: layout style; }
/* A set width makes the fixed layout apply: columns keep the widths below whatever rows are shown. */
.leaderboard table, #vs-result table, #recommendations-result table { width: 100%; table-layout: fixed; }
.leaderboard table { border-collapse: separate; border-spacing: 0; }
.leaderboard tbody tr { border-top: 0; }
.leaderboard tbody td { border-bottom: 1px solid var(--line); }
.leaderboard tbody tr:last-child td { border-bottom: 0; }
.leaderboard th { height: 30px; padding: 4px 5px; line-height: 18px; }
.leaderboard td { height: 26px; padding: 3px 5px; line-height: 18px; }
.leaderboard thead th { z-index: 1; }
.leaderboard th:first-child { width: 30px; }
.leaderboard th.main-col, .leaderboard td.main-cell { width: 20px; text-align: center; padding-left: 1px; padding-right: 1px; }
.leaderboard th.main-col { text-transform: none; cursor: default; }
.leaderboard th.model-col { width: 180px; text-align: left; }
.leaderboard td.model { text-align: left; }
.leaderboard th[data-k="cost"] { width: 62px; }
.leaderboard th[data-k="time"] { width: 64px; }
.leaderboard th[data-k="score"] { width: 70px; }
.leaderboard th[data-k="tb"] { width: 64px; }
.leaderboard th[data-k="fcode"] { width: 72px; }
.leaderboard th[data-k="agentic"] { width: 72px; }
.leaderboard th[data-k="autobench"] { width: 68px; }
.leaderboard th[data-k="threed"] { width: 54px; }
.leaderboard th[data-k="no_halluc"] { width: 76px; }
.leaderboard th.fav-col, .leaderboard th.vs-col { width: 29px; }
.leaderboard th.hide-col { width: 32px; text-transform: none; cursor: default; }
.leaderboard th.fav-col, .leaderboard td.fav-cell,
.leaderboard th.vs-col, .leaderboard td.vs-cell-col,
.leaderboard th.hide-col, .leaderboard td.hide-cell { text-align: center; padding-left: 2px; padding-right: 2px; }
.leaderboard th.model-col, .leaderboard td.model { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; padding-right: 4px; }
.leaderboard th.effort-col, .leaderboard td.effort-col { width: 86px; text-align: left; padding-left: 4px; padding-right: 2px; }
.leaderboard th.effort-col { letter-spacing: .02em; }
.leaderboard td.effort-col .effort { margin-left: 0; }
/* A header cell is split into two full-height zones: the name sorts, all the rest of the cell filters. */
.leaderboard th:is([data-k], .model-col) { padding: 0; }
.th-inner { display: flex; height: 29px; }
.th-inner > * { display: flex; align-items: center; flex: none; border-radius: 5px; }
.model-col .th-inner > span { padding: 0 2px 0 5px; }
.filter-btn { flex: 1 0 auto; justify-content: flex-end; padding: 0 1px 0 2px; border: 0; background: none; color: var(--muted); cursor: pointer; }
:is(.effort-col, .model-col) .filter-btn { justify-content: flex-start; padding: 0; }
.filter-btn svg { box-sizing: content-box; width: 11px; height: 11px; padding: 4px; border-radius: 4px; opacity: .68; }
.filter-btn:hover, .filter-btn[aria-expanded="true"] { background: var(--accent-soft); color: var(--accent); }
.th-inner > button:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; box-shadow: none; }
.filter-btn.active svg { opacity: 1; color: var(--accent); background: var(--accent-soft); }
.col-filter-popover { position: fixed; z-index: 40; min-width: 170px; max-width: 240px; padding: 8px;
  background: var(--panel); border: 1px solid var(--line-strong); border-radius: 10px; box-shadow: var(--shadow);
  font-size: 12px; color: var(--text); }
.col-filter-popover[hidden] { display: none; }
.col-filter-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 6px; font-size: 11px; font-weight: 600; color: var(--muted); }
.col-filter-clear { border: 0; background: none; padding: 0; font: inherit; font-size: 11px; color: var(--accent); cursor: pointer; }
.col-filter-clear:hover { text-decoration: underline; }
.col-filter-hide { width: 100%; margin-top: 6px; padding: 4px 6px; border: 0; border-radius: 6px; background: none; font: inherit; text-align: left; color: var(--muted); cursor: pointer; }
.col-filter-hide:hover:not(:disabled) { background: var(--row-hover); color: var(--text); }
.col-filter-hide:disabled { opacity: .4; cursor: default; }
.col-filter-popover input[type="search"], .col-filter-popover select { width: 100%; min-width: 0; height: 28px; padding: 2px 8px; font-size: 12px; border-radius: 7px; }
.col-filter-checks { display: flex; flex-direction: column; gap: 3px; max-height: 220px; overflow: auto; }
.col-filter-check { display: flex; align-items: center; gap: 6px; padding: 2px 4px; border-radius: 5px; cursor: pointer; font-size: 12px; }
.col-filter-check:hover { background: var(--row-hover); }
.col-filter-check input { flex: none; min-width: 0; width: 14px; height: 14px; margin: 0; }
.col-filter-check .effort { margin-left: 0; }
.col-filter-check.select-all { padding-bottom: 5px; margin-bottom: 3px; border-bottom: 1px solid var(--line); font-weight: 600; }
/* The sort arrow sits in the cell's right padding, so it never pushes the label or funnel. */
.leaderboard td:not([class~="rank"], .main-cell, .model, .effort-col, .fav-cell, .vs-cell-col, .hide-cell) { padding-right: 14px; }
.sort-indicator { position: absolute; left: calc(100% - 13px); font-size: 10px; letter-spacing: -.08em; pointer-events: none; }
.effort-col .sort-indicator { left: calc(100% + 20px); }
.sort-button { position: relative; border: 0; padding: 0 14px 0 2px; background: none; color: inherit; font: inherit; cursor: pointer; }
.effort-col .sort-button { padding: 0 1px 0 4px; }
.sort-button:hover { color: var(--sort); background: color-mix(in srgb, var(--sort) 14%, transparent); }
#q[aria-invalid="true"] { border-color: #e57373; }
/* One green for the whole Compare table: --s (0–100%) says how close a value is to the best of its row. */
.grade { --ink: #047857; --bar: #059669; color: color-mix(in oklab, var(--ink) var(--s), var(--muted)); }
.grade.top { background: rgba(16, 185, 129, .08); font-weight: 700; }
@media (prefers-color-scheme: dark) { .grade { --ink: #34d399; --bar: #34d399; } }
.winner { color: #047857; background: rgba(16, 185, 129, .08); --vs-bar: #059669; font-weight: 700; }
@media (prefers-color-scheme: dark) {
  .winner { color: #34d399; background: rgba(16, 185, 129, .09); --vs-bar: #34d399; }
}
.badge { display: inline-block; font-size: 10px; margin-left: 6px; padding: 1px 5px;
  border: 1px solid currentColor; border-radius: 4px; }
#vs-result th { text-transform: none; letter-spacing: 0; white-space: nowrap; cursor: default; }
#vs-result tbody tr { cursor: default; }
/* Columns keep one width however many models are picked: two sit on the left instead of stretching across. */
#vs-result:not(.is-empty) { width: fit-content; max-width: 100%; }
#vs-result { overflow: auto; overflow-anchor: none; min-height: 0; contain: layout style; }
#vs-result.is-empty { min-height: 38px; border-style: dashed; background: transparent; box-shadow: none; display: flex; align-items: center; justify-content: center; }
#vs-result.is-empty .empty { padding: 6px 14px; font-size: 12px; display: flex; align-items: center; justify-content: center; }
#vs-result th { height: 28px; padding: 3px 9px; font-size: 11px; overflow: hidden; text-overflow: ellipsis; }
#vs-result td { height: 28px; padding: 3px 9px; line-height: 15px; font-size: 12px; }
#vs-result th:first-child, #vs-result td:first-child { width: 104px; }
#vs-result td:first-child { color: var(--muted); font-size: 11px; font-weight: 500; }
#vs-result .differs td:first-child { color: var(--text); font-weight: 700; }
#vs-result td { --vs-bar: color-mix(in srgb, var(--muted) 55%, transparent); }
#vs-result td.grade { --vs-bar: color-mix(in oklab, var(--bar) var(--s), color-mix(in srgb, var(--muted) 55%, transparent)); }
.vs-dir { margin-left: 3px; font-size: 10px; opacity: .65; }
#vs-result th:not(:first-child), #vs-result td:not(:first-child) { text-align: right; }
#vs-result .vs-diff { width: 67px; padding-left: 4px; font-size: 11.5px; font-weight: 600; font-variant-numeric: tabular-nums; }
#vs-result th.vs-diff { color: var(--muted); font-size: 11px; }
#vs-result .differs .vs-diff.gain { background: color-mix(in srgb, #10b981 12%, transparent); } #vs-result .differs .vs-diff.loss { background: color-mix(in srgb, #f43f5e 11%, transparent); }
.vs-cell { display: flex; flex-direction: column; align-items: flex-end; gap: 3px; }
.vs-val { line-height: 1.15; }
.gain { color: #047857; --vs-bar: #059669; } .loss { color: #be123c; --vs-bar: #e11d48; } .close { color: var(--muted); --vs-bar: #94a3b8; }
@media (prefers-color-scheme: dark) { .gain { color: #34d399; --vs-bar: #34d399; } .loss { color: #fda4af; --vs-bar: #fb7185; } .close { --vs-bar: #64748b; } }
#vs-summary { margin-bottom: 8px; overflow-x: auto; }
#vs-summary { width: fit-content; max-width: 100%; }
#vs-summary table { width: 880px; table-layout: fixed; }
#vs-summary th { height: 28px; padding: 3px 9px; font-size: 11px; text-align: left; text-transform: none; letter-spacing: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; cursor: default; }
#vs-summary td { height: 38px; padding: 4px 9px; font-size: 12px; text-align: left; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
#vs-summary tbody tr { cursor: default; }
#vs-summary th:first-child { width: 225px; } #vs-summary th:last-child { width: 285px; }
.trade { display: flex; align-items: center; gap: 8px; font-variant-numeric: tabular-nums; }
.trade b { flex: none; width: 46px; text-align: right; font-weight: 600; }
.trade .vs-track { flex: 1; max-width: none; margin: 0; height: 5px; }
.verdict b { display: block; font-size: 12px; line-height: 1.3; } .verdict small { display: block; font-size: 10.5px; line-height: 1.3; color: var(--muted); overflow: hidden; text-overflow: ellipsis; }
.vs-track { width: 100%; max-width: 110px; margin-left: auto; height: 3px; border-radius: 999px; background: rgba(148, 163, 184, .16); overflow: hidden; }
.vs-fill { display: block; height: 100%; border-radius: 999px; background: var(--vs-bar, var(--accent)); }
@media (max-width: 600px) {
  main { padding: 12px 10px 20px; }
  .tabs { width: 100%; }
  .tabs button { flex: 1; padding: 6px 8px; }
  .header-actions { width: 100%; }
  .header-actions #q { flex: 1; width: auto; }
  .toolbar-right { flex-basis: 100%; flex-wrap: wrap; }
  th, td { padding: 6px 8px; }
}
.comparison { margin-top: 8px; }
.comparison-meta { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; min-width: 0; }
.comparison-meta .sub { margin: 0; }
.recommendations { margin-top: 10px; }
.recommendations h2 { font-size: 13.5px; margin: 0; }
.recommendation-heading { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; margin-bottom: 6px; }
.recommendation-meta { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; min-width: 0; }
.recommendation-meta .sub { margin: 0; }
.weight-control { display: flex; align-items: center; gap: 10px; font-size: 11.5px; color: var(--muted); }
.weight-control span:last-child { text-align: right; }
.weight-control span { min-width: 62px; white-space: nowrap; font-variant-numeric: tabular-nums; }
#cost-share { color: var(--accent); } #time-share { color: var(--time); }
/* One bar split in two: the left part is the cost share, the right part the time share. */
.weight-control input { appearance: none; flex: none; width: 140px; min-width: 0; height: 6px; padding: 0; border: 0; border-radius: 999px; cursor: pointer;
  background: linear-gradient(to right, var(--accent) var(--pct, 60%), var(--time) var(--pct, 60%)); }
.weight-control input:focus { box-shadow: none; }
.weight-control input::-webkit-slider-thumb { appearance: none; width: 14px; height: 14px; border: 0; border-radius: 50%;
  background: var(--text); box-shadow: 0 0 0 3px var(--bg); transition: transform .12s ease; }
.weight-control input:is(:hover, :focus-visible)::-webkit-slider-thumb { transform: scale(1.15); }
.weight-control input::-moz-range-track { background: transparent; }
.weight-control input::-moz-range-thumb { width: 14px; height: 14px; border: 0; border-radius: 50%; background: var(--text); box-shadow: 0 0 0 3px var(--bg); }
#recommendations-result { overflow: auto; min-height: 158px; contain: layout style; }
#recommendations-result .empty { min-height: 156px; display: flex; align-items: center; justify-content: center; }
#recommendations-result th:first-child, #recommendations-result td:first-child { width: 34px; }
#recommendations-result th:nth-child(2), #recommendations-result td:nth-child(2) { width: 196px; text-align: left; }
#recommendations-result th:nth-child(3), #recommendations-result td:nth-child(3) { width: 90px; text-align: left; }
#recommendations-result td:nth-child(3) .effort { margin-left: 0; }
#recommendations-result :is(th, td):nth-child(n+4) { width: 62px; }
#recommendations-result :is(th, td):last-child { width: 116px; }
.value-cell { display: flex; align-items: center; justify-content: flex-end; gap: 8px; }
.value-cell .vs-track { margin: 0; width: 48px; height: 4px; }
td:not(.winner) > .value-cell { --vs-bar: color-mix(in srgb, var(--best) 50%, transparent); }
.value-cell b { width: 40px; font-weight: inherit; }
#recommendations-result td, #recommendations-result th { height: 26px; padding: 3px 10px; }
#recommendations-result td.model { overflow: hidden; text-overflow: ellipsis; }
#recommendations-result th, #recommendations-result tr { cursor: default; }
.comparison h2 { font-size: 13.5px; margin: 0; }
.compare-heading { margin-bottom: 5px; }
.comparison select { min-width: 0; max-width: 100%; }
.comparison label { display: flex; align-items: center; gap: 8px; }
.comparison th:first-child, .comparison td:first-child { text-align: left; }
.card { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; overflow-x: auto; box-shadow: var(--shadow); }
table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
th, td { padding: 6px 10px; text-align: right; white-space: nowrap; }
#vs-result th + th, #vs-result td + td { border-left: 1px solid var(--line); }
thead th { position: sticky; top: 0; background: var(--panel-2); border-bottom: 1px solid var(--line-strong);
  font-size: 11px; font-weight: 600; letter-spacing: .01em; color: var(--muted); cursor: default;
  user-select: none; }
thead th.sorted { color: var(--sort); }
tbody tr { border-top: 1px solid var(--line); cursor: pointer; transition: background .1s ease; }
tbody tr:hover { background: var(--row-hover); }
.leaderboard tr.favorite td:first-child { box-shadow: inset 2px 0 var(--row-maker, var(--favorite-accent)); }
tbody tr.sel { background: var(--sel-bg); }
.leaderboard tbody tr.sel td { box-shadow: inset 0 1px var(--accent), inset 0 -1px var(--accent); }
.leaderboard tbody tr.sel td:first-child { box-shadow: inset 4px 0 var(--accent), inset 0 1px var(--accent), inset 0 -1px var(--accent); color: var(--accent); font-weight: 700; }
.leaderboard tbody tr.sel td:last-child { box-shadow: inset -1px 0 var(--accent), inset 0 1px var(--accent), inset 0 -1px var(--accent); }
.leaderboard tbody tr { scroll-margin-top: 30px; }
.leaderboard tr.sel:focus-visible { outline: none; }  /* the selection frame already shows it */
.leaderboard tr.favorite td.model { font-weight: 650; }
td.rank { color: var(--muted); width: 36px; font-size: 12px; }
td.model { font-weight: 500; }
td.model.tier-top { font-weight: 550; }
td.model.tier-low { font-weight: 400; }
.effort { display: inline-block; margin-left: 5px; padding: 0 5px; border-radius: 999px; font-size: 10.5px;
  font-weight: 500; line-height: 16px; vertical-align: 1px; color: var(--eff);
  background: color-mix(in srgb, var(--eff) 13%, transparent); border: 1px solid color-mix(in srgb, var(--eff) 30%, transparent); }
.effort-non-reasoning, .effort-minimal { --eff: var(--eff-none); background: transparent; font-weight: 400; }
.effort-low { --eff: var(--eff-low); font-weight: 400; }
.effort-medium { --eff: var(--eff-medium); }
.effort-high { --eff: var(--eff-high); }
.effort-xhigh { --eff: var(--eff-xhigh); font-weight: 550; }
.effort-max { --eff: var(--eff-max); font-weight: 600; }
.legend .effort { margin-left: 2px; font-size: 10px; line-height: 15px; }
td.cost { font-weight: 600; }
td.best { color: var(--best); font-weight: 700; }
td.best span { padding: 0; }
td.good { color: var(--good); }
td.poor, td.none { color: var(--poor); }
.shared-mark { color: var(--muted); font-size: 10px; font-weight: 400; margin-right: 4px; }
td.hi-1 { color: var(--hi-1-fg); font-weight: 500; }
td.hi-2 { color: var(--hi-2-fg); font-weight: 550; }
td.hi-3 { color: var(--hi-3-fg); font-weight: 600; }
td.hi-4 { color: var(--hi-4-fg); font-weight: 600; }
td.hi-1.best-mark, td.hi-2.best-mark, td.hi-3.best-mark, td.hi-4.best-mark { font-weight: 700; }
td.best-muted { color: var(--text); font-weight: 600; }
.hi-swatch { display: inline-block; width: 8px; height: 8px; border-radius: 2px; vertical-align: -1px; margin-left: 2px; }
.legend { display: flex; flex-wrap: wrap; gap: 6px 10px; color: var(--muted); font-size: 11px; margin-top: 6px; padding: 0 2px; }
.legend b.best { color: var(--best); } .legend b.good { color: var(--good); } .legend b.poor { color: var(--poor); }
.detail { margin-top: 6px; background: var(--panel); border: 1px solid var(--line); border-radius: 10px; box-shadow: var(--shadow);
  padding: 6px 10px; min-height: 62px; contain: layout style; display: flex; flex-direction: column; gap: 5px; }
.detail .name { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; min-height: 20px; font-size: 13px; font-weight: 600; }
.detail .detail-meta { color: var(--muted); font-weight: 400; font-size: 11.5px; }
.detail .detail-pill { font-size: 10.5px; font-weight: 500; color: var(--muted); background: var(--chip); padding: 1px 6px; border-radius: 999px; }
.detail .detail-link { margin-left: auto; font-size: 11px; font-weight: 500; text-decoration: none; color: var(--accent);
  padding: 2px 8px; border-radius: 999px; background: var(--accent-soft); }
.detail .detail-link:hover { text-decoration: underline; }
.detail-kpis { display: flex; flex-wrap: wrap; align-items: center; min-height: 24px; gap: 5px; }
.detail .kpi { background: var(--panel-2); border: 1px solid var(--line); border-radius: 7px; padding: 2px 8px; min-width: 0;
  display: inline-flex; align-items: baseline; gap: 6px; }
.detail .k, .detail .v { white-space: nowrap; }
.detail .k { color: var(--muted); font-size: 10.5px; } .detail .v { font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; }
.empty { padding: 24px; text-align: center; color: var(--muted); }
a { color: var(--accent); }
</style>
</head>
<body>
<main>
  <header class="report-header">
    <h1 class="brand" title="AI Model Comparison"><svg class="brand-mark" viewBox="0 0 24 24" aria-hidden="true"><rect x="1.5" y="1.5" width="21" height="21" rx="5.5" fill="var(--brand-bg)" stroke="var(--line-strong)" stroke-width="1.2"/><rect x="5" y="12.5" width="3.5" height="6.5" rx="1" fill="var(--maker-Google)"/><rect x="10.25" y="9" width="3.5" height="10" rx="1" fill="var(--maker-OpenAI)"/><rect x="15.5" y="10.8" width="3.5" height="8.2" rx="1" fill="var(--maker-Anthropic)"/><path d="M6.75 9.8 12 6.2 17.25 8.1" fill="none" stroke="var(--text)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg><span>AI</span><span class="brand-sub">Comp</span></h1>
    <div class="maker-controls">
      <div class="tabs" id="tabs"></div>
      <label class="toggle maker-toggle" title="Multi maker: show several makers at once. Click a maker to add or remove it."><input id="maker-multi" type="checkbox" role="switch" aria-label="Multi maker"><span>Multi</span></label>
    </div>
    <div class="header-actions">
    <input id="q" type="search" aria-label="Search models" placeholder="Search" title="Search model or maker; regex allowed.">
    <div class="presets-menu" id="presets-menu">
      <button class="quiet-button has-menu" id="presets-trigger" type="button" aria-haspopup="dialog" aria-expanded="false" title="Save, load, or manage named filter presets.">Presets</button>
      <div class="presets-popover" id="presets-popover" role="dialog" aria-label="Filter presets" hidden></div>
    </div>
    <button class="quiet-button" id="reset-filters" type="button" aria-label="Restore defaults" title="Restore saved defaults; clear VS.">Reset</button>
    </div>
  </header>
  <div class="toolbar-top">
    <div class="score-filter">
      <label for="top" title="Top models by Intelligence.">Top</label>
      <select id="top" aria-label="Top models by Intelligence" title="Top models by Intelligence.">
        <option value="20" selected>20</option><option value="30">30</option>
        <option value="40">40</option><option value="50">50</option>
      </select>
    </div>
    <div class="score-filter">
      <label for="released" title="Latest = each brand's two newest versions; + Prev = also the generation right before, to compare; months = released within that time.">Release</label>
      <select id="released" title="Latest = each brand's two newest versions; + Prev = also the generation right before, to compare; months = released within that time.">
        <option value="latest">Latest</option><option value="prev">+ Prev</option><option value="6">6 mo</option>
        <option value="12">12 mo</option><option value="all">All</option>
      </select>
    </div>
    <button class="quiet-button" id="clear-filters" type="button"></button>
    <span id="result-count" role="status"></span>
    <div class="toolbar-right">
      <button class="quiet-button" id="clear-favorites" type="button" title="Clear every favorite." hidden></button>
      <button class="quiet-button" id="jump-compare" type="button" title="Jump to comparison." hidden></button>
      <span id="sort-order"></span>
      <label class="toggle maker-toggle" title="Multi sort: click column names in order. The next column breaks ties in the one before."><input id="multi-sort" type="checkbox" role="switch" aria-label="Multi sort"><span>Multi</span></label>
      <div class="cols-menu" id="cols-menu">
        <button class="quiet-button has-menu cols-trigger" id="cols-trigger" type="button" aria-haspopup="dialog" aria-expanded="false" title="Show, hide, or reorder table columns.">Columns</button>
        <div class="cols-popover" id="cols-popover" role="dialog" aria-label="Table columns" hidden></div>
      </div>
    </div>
  </div>
  <div class="card leaderboard" tabindex="0" role="region" aria-label="Model leaderboard"><table><thead><tr id="head"></tr></thead><tbody id="body"></tbody></table></div>
  <div class="legend">
    <span><b class="best">Best</b> · <b class="good">●</b> Top 30% · <b class="poor">●</b> Bottom 30%</span><span>Green: Int 50+ · Term 60+ · FrCode 45+ · Agent 80+ · No-Hal 70+ · 3D 1400+ <span class="hi-swatch" style="background:var(--hi-1-fg)"></span><span class="hi-swatch" style="background:var(--hi-2-fg)"></span><span class="hi-swatch" style="background:var(--hi-3-fg)"></span><span class="hi-swatch" style="background:var(--hi-4-fg)"></span></span>
  </div>
  <div class="detail" id="detail"></div>
  <section class="hidden-panel" id="hidden-panel" aria-labelledby="hidden-title" hidden>
    <h2 id="hidden-title"></h2>
    <div class="hidden-list" id="hidden-list"></div>
    <button id="restore-hidden" type="button" title="Show every hidden model again.">Restore all</button>
  </section>
  <section class="comparison" aria-labelledby="vs-title" tabindex="-1">
    <div class="compare-heading">
      <div class="comparison-meta">
        <h2 id="vs-title">Compare <span id="compare-count">0 / 4</span></h2>
        <p class="sub" id="vs-legend">Diff = against the cheapest pick · Stronger green = closer to the best · Bold = 5% apart or more</p>
      </div>
      <div class="compare-actions">
        <button id="compare-mains" class="quiet-button" type="button" title="Compare all Main (M) models across providers.">VS Mains</button>
        <button id="clear-compare" class="quiet-button" type="button">Clear</button>
      </div>
    </div>
    <div class="card" id="vs-summary" aria-live="polite" hidden></div>
    <div class="card" id="vs-result" aria-live="polite"></div>
  </section>
  <section class="recommendations" aria-labelledby="recommendations-title">
    <div class="recommendation-heading">
      <div class="recommendation-meta">
        <h2 id="recommendations-title">Recommended</h2>
        <p class="sub" id="recommendation-summary"></p>
      </div>
      <div class="weight-control"><span>Cost <b id="cost-share"></b></span>
        <input id="cost-weight" type="range" min="0" max="100" step="10" value="60" aria-label="Cost weight as a percentage; the rest is time">
        <span>Time <b id="time-share"></b></span></div>
    </div>
    <div class="card" id="recommendations-result" aria-live="polite"></div>
  </section>
  <footer class="report-footer"><div class="sub" id="sub"></div></footer>
</main>
<div id="settings-status" class="settings-toast" role="status"></div>
<div id="col-filter-popover" class="col-filter-popover" role="dialog" aria-label="Column filter" hidden></div>
<script>
const D = /*DATA*/null;
const state = { maker: "all", makers: [], makerMulti: false, top: 20, q: "", min: 40, terminalMin: 0, fcodeMin: 0, agenticMin: 0, autobenchMin: 0, threedMin: 0, noHallucMin: 0, hiddenCols: [], colOrder: [], efforts: [], costMax: 0, timeMax: 0, released: "latest", sort: "cost", desc: false, sel: null, ...D.view, compare: [], multi: false, sortKeys: [], costWeight: 60 };
const ALL_METRIC_KEYS = D.metrics.map((m) => m.key);
const DEFAULT_HIDDEN = D.metrics.filter((m) => m.optional).map((m) => m.key);
state.hiddenCols = [...DEFAULT_HIDDEN];
const customHidden = (cols) => cols.length !== DEFAULT_HIDDEN.length || cols.some((k) => !DEFAULT_HIDDEN.includes(k));
function normalizeColOrder(order) {
  if (!Array.isArray(order) || !order.length) return [];
  const valid = [...new Set(order.filter((k) => ALL_METRIC_KEYS.includes(k)))];
  ALL_METRIC_KEYS.forEach((k, i) => { if (!valid.includes(k)) valid.splice(valid.indexOf(ALL_METRIC_KEYS[i - 1]) + 1, 0, k); });
  return valid.every((k, i) => k === ALL_METRIC_KEYS[i]) ? [] : valid;
}
function orderedMetrics() {
  const keys = state.colOrder.length ? state.colOrder : ALL_METRIC_KEYS;
  return keys.map((k) => metric(k)).filter(Boolean);
}
function visibleMetrics() {
  const hidden = new Set(state.hiddenCols);
  const vis = orderedMetrics().filter((m) => !hidden.has(m.key));
  return vis.length ? vis : orderedMetrics();
}
const MAKER_KEYS = Object.keys(D.makers).filter((k) => k !== "all");
state.makers = state.maker && state.maker !== "all" && Object.hasOwn(D.makers, state.maker) ? [state.maker] : [];
const $ = (id) => document.getElementById(id);
const metric = (k) => D.metrics.find((m) => m.key === k);
const EFFORT_RX = /^(.*?)\s*\((non-reasoning|minimal|low|medium|high|xhigh|max)\)\s*$/i;
const EFFORT_ORDER = { "non-reasoning": 0, minimal: 1, low: 2, medium: 3, high: 4, xhigh: 5, max: 6 };
const EFFORT_FILTER_KEYS = ["minimal", "low", "medium", "high", "xhigh", "max"];
const COST_MAX_OPTIONS = [0, 0.5, 1, 2, 5, 10];
const TIME_MAX_OPTIONS = [0, 60, 180, 300, 600, 1200];
const EFFORT_META = { key: "effort", head: "Effort", high: true, help: "How long the model thinks, low to max.\nMore effort usually scores higher but costs more and takes longer." };
const measuredAt = (key, m) => key === "agentic" && m.agentic != null && m.lb_shared && m.lb_effort ? m.lb_effort : "";
const sortMeta = (k) => k === "effort" ? EFFORT_META : metric(k);
function splitModelName(name) {
  const match = String(name ?? "").match(EFFORT_RX);
  return match ? { base: match[1], effort: match[2].toLowerCase() } : { base: String(name ?? ""), effort: null };
}
function effortValue(m) {
  const { effort } = splitModelName(m?.name);
  return effort != null && Object.hasOwn(EFFORT_ORDER, effort) ? EFFORT_ORDER[effort] : null;
}
const modelIndexes = new Map(D.models.map((model, index) => [model, index]));
const familyId = (m) => m.slug || m.name.replace(/\s*\([^)]*\)\s*$/, "").trim().toLowerCase();
const makerTierMap = (() => {
  const byCreator = new Map();
  for (const m of D.models) {
    if (!D.colors[m.creator]) continue;
    const fam = familyId(m);
    let families = byCreator.get(m.creator);
    if (!families) byCreator.set(m.creator, families = new Map());
    const cur = families.get(fam) || { score: -Infinity, price: -Infinity, hasLatest: false };
    if (m.score > cur.score) cur.score = m.score;
    if ((m.price_out ?? -Infinity) > cur.price) cur.price = m.price_out;
    if (!m.old) cur.hasLatest = true;
    families.set(fam, cur);
  }
  const map = new Map();
  for (const [creator, families] of byCreator) {
    const ranked = [...families.entries()]
      .sort((a, b) => Number(b[1].hasLatest) - Number(a[1].hasLatest) || b[1].score - a[1].score || b[1].price - a[1].price);
    const activeCount = ranked.filter(([, v]) => v.hasLatest).length || ranked.length;
    ranked.forEach(([fam, info], i) => {
      if (!info.hasLatest && activeCount > 0) {
        map.set(`${creator}|${fam}`, { pct: 55, cls: "tier-low" });
        return;
      }
      const ratio = activeCount <= 1 ? 1 : 1 - i / (activeCount - 1);
      const cls = ratio >= 0.85 ? "tier-top" : ratio <= 0.35 ? "tier-low" : "";
      map.set(`${creator}|${fam}`, { pct: 100, cls });
    });
  }
  return map;
})();
function makerVar(creator) {
  return D.colors[creator] ? `var(--maker-${creator}, ${D.colors[creator]})` : "";
}
// One colour per model family; a family not listed here takes its maker's colour.
const FAMILIES = ["fable", "opus", "sonnet", "haiku", "astra", "sol", "terra", "luna", "neon", "carbon", "hydrogen", "helium"];
function modelVar(m) {
  const base = makerVar(m?.creator);
  const family = base && m.name.toLowerCase().split(/[\s(]+/).find((word) => FAMILIES.includes(word));
  return family ? `var(--fam-${family})` : base;
}
function modelTone(m) {
  const base = modelVar(m);
  if (!base) return { color: "inherit", cls: "" };
  const tier = makerTierMap.get(`${m.creator}|${familyId(m)}`) || { pct: 100, cls: "" };
  const color = tier.pct >= 100 ? base : `color-mix(in srgb, ${base} ${tier.pct}%, var(--maker-fade))`;
  return { color, cls: tier.cls };
}
const STORAGE_KEY = "ai-analysis.ui.v1";
const DEFAULT_KEY = "ai-analysis.defaults.v1";
const FAVORITES_KEY = "ai-analysis.favorites.v1";
const HIDDEN_KEY = "ai-analysis.hidden.v1";
const MAIN_KEY = "ai-analysis.main.v1";
const modelId = (model) => JSON.stringify([model.creator, model.name]);
const modelIdToIndex = new Map(D.models.map((m, i) => [modelId(m), i]));
const favorites = new Set();
try {
  const saved = JSON.parse(localStorage.getItem(FAVORITES_KEY));
  if (Array.isArray(saved)) for (const id of saved) if (typeof id === "string") favorites.add(id);
} catch { /* Favorites still work when storage is unavailable or invalid. */ }
const hiddenModels = new Set();
try {
  const saved = JSON.parse(localStorage.getItem(HIDDEN_KEY));
  if (Array.isArray(saved)) for (const id of saved) if (typeof id === "string") hiddenModels.add(id);
} catch { /* Hidden models still work when storage is unavailable or invalid. */ }
const mainModels = new Map();
try {
  const raw = localStorage.getItem(MAIN_KEY);
  if (raw) {
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) {
      for (const [k, v] of Object.entries(parsed)) if (typeof v === "string") mainModels.set(k, v);
    } else if (Array.isArray(parsed) && typeof parsed[0] === "string") {
      mainModels.set(parsed[0], raw);
    }
  }
} catch { /* Main models still work when storage is unavailable. */ }
function saveMain() {
  try {
    if (mainModels.size) localStorage.setItem(MAIN_KEY, JSON.stringify(Object.fromEntries(mainModels)));
    else localStorage.removeItem(MAIN_KEY);
  } catch { /* Keep current main models when storage is unavailable. */ }
}
function isMainModel(m) {
  return Boolean(m && mainModels.get(m.creator) === modelId(m) && !hiddenModels.has(modelId(m)));
}
function mainModelIndices() {
  const out = [];
  for (const id of mainModels.values()) {
    if (hiddenModels.has(id)) continue;
    const idx = modelIdToIndex.get(id);
    if (idx != null) out.push(idx);
  }
  return out;
}
function toggleMainModel(index) {
  const model = D.models[index];
  if (!model) return;
  const id = modelId(model);
  if (mainModels.get(model.creator) === id) {
    mainModels.delete(model.creator);
    saveMain();
    render();
    settingsFeedback(null, `${model.creator} Main cleared`);
  } else {
    mainModels.set(model.creator, id);
    saveMain();
    render();
    settingsFeedback(null, `${model.creator} Main: ${model.name}`);
  }
}
function saveHidden() {
  try { localStorage.setItem(HIDDEN_KEY, JSON.stringify([...hiddenModels])); }
  catch { /* Keep current hidden models when storage is unavailable. */ }
}
function hideModel(index) {
  const model = D.models[index];
  if (!model) return;
  const id = modelId(model);
  hiddenModels.add(id);
  saveHidden();
  if (mainModels.get(model.creator) === id) { mainModels.delete(model.creator); saveMain(); }
  state.compare = state.compare.filter((i) => i !== index);
  if (state.sel === index) state.sel = null;
  render();
  settingsFeedback(null, `Hidden: ${model.name} · listed above Compare`);
}
function unhideModels(ids) {
  for (const id of ids) hiddenModels.delete(id);
  saveHidden();
  render();
}
function clearHiddenModels() {
  if (!hiddenModels.size) return;
  hiddenModels.clear();
  saveHidden();
  render();
  settingsFeedback(null, "All hidden models restored");
}
function saveFavorites() {
  try { localStorage.setItem(FAVORITES_KEY, JSON.stringify([...favorites])); }
  catch { /* Keep the current selection when storage is unavailable. */ }
}
function updateFavoriteRows() {
  for (const input of document.querySelectorAll("#body [data-favorite]")) {
    const model = D.models[+input.dataset.favorite];
    input.checked = favorites.has(modelId(model));
    input.closest("tr").classList.toggle("favorite", input.checked);
  }
  renderClearFavorites();
}
function toggleFavorite(index, checked) {
  const model = D.models[index];
  if (!model) return;
  const id = modelId(model);
  if (checked) favorites.add(id); else favorites.delete(id);
  saveFavorites();
}
function renderClearFavorites() {
  $("clear-favorites").hidden = favorites.size === 0;
  $("clear-favorites").textContent = `Fav ${favorites.size} ×`;
}
const MINIMUMS = [
  { col: "score", key: "min", value: (m) => m.score, options: [0, 40, 45, 50, 55, 60] },
  { col: "tb", key: "terminalMin", value: (m) => m.tb == null ? null : m.tb * 100, options: [0, 40, 45, 50, 55, 60] },
  { col: "fcode", key: "fcodeMin", value: (m) => m.fcode == null ? null : m.fcode * 100, options: [0, 30, 35, 40, 45, 50] },
  { col: "agentic", key: "agenticMin", value: (m) => m.agentic, options: [0, 70, 75, 80] },
  { col: "autobench", key: "autobenchMin", value: (m) => m.autobench == null ? null : m.autobench * 100, options: [0, 50, 60, 70, 80, 90] },
  { col: "threed", key: "threedMin", value: (m) => m.threed, options: [0, 1200, 1300, 1400, 1500] },
  { col: "no_halluc", key: "noHallucMin", value: (m) => m.no_halluc == null ? null : m.no_halluc * 100, options: [0, 40, 50, 60, 70, 80] },
].map((f) => ({ ...f, available: D.models.some((m) => f.value(m) != null) }));
const minimumFor = (col) => MINIMUMS.find((f) => f.col === col);
const filterKey = (col) => ({ cost: "costMax", time: "timeMax" })[col] ?? minimumFor(col).key;
const isFiltered = (col) => col === "model" ? Boolean(state.q) : col === "effort" ? state.efforts.length > 0 : state[filterKey(col)] > 0;
function restoreSettings(source, useExplicit = true) {
  try {
    const saved = JSON.parse(source === undefined ? localStorage.getItem(STORAGE_KEY) || localStorage.getItem(DEFAULT_KEY) : source);
    if (saved && typeof saved === "object") {
      if (typeof saved.makerMulti === "boolean") state.makerMulti = saved.makerMulti;
      if (Array.isArray(saved.makers)) {
        state.makers = [...new Set(saved.makers.filter((k) => MAKER_KEYS.includes(k)))];
        if (!state.makerMulti && state.makers.length > 1) state.makers = [state.makers[0]];
        state.maker = state.makers.length === 1 ? state.makers[0] : "all";
      } else if (Object.hasOwn(D.makers, saved.maker)) {
        state.maker = saved.maker;
        state.makers = saved.maker === "all" ? [] : [saved.maker];
      }
      if (Number.isInteger(saved.top) && saved.top >= 0) state.top = saved.top;
      if (typeof saved.q === "string") state.q = saved.q;
      if ([...$("released").options].some((o) => o.value === saved.released)) state.released = saved.released;
      if (Number.isFinite(saved.costWeight) && saved.costWeight >= 0 && saved.costWeight <= 100) state.costWeight = saved.costWeight;
      for (const { key } of MINIMUMS) if (Number.isFinite(saved[key])) state[key] = saved[key];
      if (Array.isArray(saved.hiddenCols)) {
        const known = Array.isArray(saved.knownCols) ? saved.knownCols : [];
        const unseen = DEFAULT_HIDDEN.filter((k) => !known.includes(k));  // an optional column newer than the saved view stays hidden
        const clean = [...new Set([...saved.hiddenCols, ...unseen].filter((k) => ALL_METRIC_KEYS.includes(k)))];
        state.hiddenCols = clean.length < ALL_METRIC_KEYS.length ? clean : [...DEFAULT_HIDDEN];
      }
      if (Array.isArray(saved.colOrder)) state.colOrder = normalizeColOrder(saved.colOrder);
      if (Array.isArray(saved.efforts)) state.efforts = [...new Set(saved.efforts.filter((k) => EFFORT_FILTER_KEYS.includes(k)))];
      if (Number.isFinite(saved.costMax) && saved.costMax >= 0) state.costMax = saved.costMax;
      if (Number.isFinite(saved.timeMax) && saved.timeMax >= 0) state.timeMax = saved.timeMax;
      if (sortMeta(saved.sort)) state.sort = saved.sort;
      state.desc = saved.desc === true; state.multi = saved.multi === true;
      if (Array.isArray(saved.sortKeys)) {
        state.sortKeys = saved.sortKeys.filter((s, i, all) => s && sortMeta(s.key) && all.findIndex((x) => x?.key === s.key) === i)
          .map((s) => ({ key: s.key, desc: s.desc === true }));
      }
      state.sel = modelIdToIndex.get(saved.sel) ?? null;  // render() falls back to the first row when it is not in the list
      if (Array.isArray(saved.compare)) {
        state.compare = [...new Set(saved.compare.filter((id) => !hiddenModels.has(id)).map((id) => modelIdToIndex.get(id)))]
          .filter((i) => i != null).slice(0, 4);
      }
    }
  } catch { /* Storage may be unavailable or contain invalid JSON. */ }
  const explicit = useExplicit ? D.view.explicit || [] : [];
  for (const key of explicit) if (["maker", "sort", "top", "q", "min", "terminalMin", "fcodeMin", "agenticMin", "threedMin", "noHallucMin", "released"].includes(key)) state[key] = D.view[key];
  if (explicit.includes("maker")) state.makers = state.maker === "all" ? [] : [state.maker];
  if (state.makers.length === MAKER_KEYS.length) state.makers = [];
  state.maker = state.makers.length === 1 ? state.makers[0] : "all";
  for (const { key, options } of MINIMUMS) state[key] = options.filter((v) => v <= state[key]).at(-1) ?? 0;
  if (explicit.includes("sort")) state.desc = false;
  if (!state.sortKeys.length || explicit.includes("sort")) state.sortKeys = [{ key: state.sort, desc: state.desc }];
  if (state.multi) { state.sort = state.sortKeys[0].key; state.desc = state.sortKeys[0].desc; }
}
function settingsSnapshot() {
  return { maker: state.maker, makers: state.makers, makerMulti: state.makerMulti, top: state.top, q: state.q,
      min: state.min, terminalMin: state.terminalMin, fcodeMin: state.fcodeMin, agenticMin: state.agenticMin, autobenchMin: state.autobenchMin, threedMin: state.threedMin, noHallucMin: state.noHallucMin,
      hiddenCols: state.hiddenCols, knownCols: ALL_METRIC_KEYS, colOrder: state.colOrder, efforts: state.efforts, costMax: state.costMax, timeMax: state.timeMax,
      released: state.released, sort: state.sort, desc: state.desc,
      multi: state.multi, sortKeys: state.sortKeys, costWeight: state.costWeight,
      compare: state.compare.map((i) => JSON.stringify([D.models[i].creator, D.models[i].name])) };
}
let lastSettingsJSON;
function saveSettings() {
  try {
    const serialized = JSON.stringify({ ...settingsSnapshot(), sel: state.sel == null ? null : modelId(D.models[state.sel]) });
    if (serialized === lastSettingsJSON) return;
    localStorage.setItem(STORAGE_KEY, serialized);
    lastSettingsJSON = serialized;
  } catch { /* Keep the controls working without persistent storage. */ }
}
restoreSettings();
function activeSorts() { return state.multi ? state.sortKeys : [{ key: state.sort, desc: state.desc }]; }
const fmt = {
  cost: (v) => v < 0.01 ? "$" + v.toFixed(3) : v < 0.1 ? "$" + v.toFixed(2) : "$" + v.toFixed(1),
  time: (v) => Math.round(v) + "s",
  score: (v) => String(Math.floor(v)),
  tb: (v) => String(Math.floor(v * 100)),
  fcode: (v) => String(Math.floor(v * 100)),
  agentic: (v) => String(Math.floor(v)),
  autobench: (v) => String(Math.floor(v * 100)),
  threed: (v) => String(Math.round(v)),
  no_halluc: (v) => String(Math.floor(v * 100)),
};
const fmtExact = {
  time: (v) => v.toFixed(1) + "s",
  score: (v) => v.toFixed(1),
  tb: (v) => (v * 100).toFixed(1),
  fcode: (v) => (v * 100).toFixed(1),
  agentic: (v) => v.toFixed(1),
  autobench: (v) => (v * 100).toFixed(1),
  no_halluc: (v) => (v * 100).toFixed(1) + "%",
};

function matchesMaker(m) {
  if (!state.makers.length) return true;
  return state.makers.some((k) => k === "other" ? !D.named.includes(m.creator) : m.creator === D.makers[k][1]);
}

const daysAgo = (days) => new Date(Date.now() - days * 864e5).toISOString().slice(0, 10);
function matchesRelease(m) {
  if (state.released === "all") return true;
  if (state.released === "latest") return !m.old;
  if (state.released === "prev") return !m.old || m.previous;
  return !m.released || m.released >= daysAgo(state.released * 30);
}

function matchingModels(hidden = { older: [], unscored: [] }) {
  let rx = null;
  $("q").setAttribute("aria-invalid", "false");
  try { rx = state.q ? new RegExp(state.q, "i") : null; } catch { $("q").setAttribute("aria-invalid", "true"); return []; }
  // A source outage leaves a whole metric empty; skip its minimum instead of hiding every model.
  const active = MINIMUMS.filter((f) => f.available && state[f.key] > 0);
  const effortSet = state.efforts.length ? new Set(state.efforts) : null;
  const list = D.models.filter((m) => !hiddenModels.has(modelId(m)) && matchesMaker(m) && (!rx || rx.test(m.name + " " + m.creator)) &&
    (!effortSet || effortSet.has(splitModelName(m.name).effort ?? "none")) &&
    (state.costMax <= 0 || m.cost <= state.costMax) &&
    (state.timeMax <= 0 || m.time == null || m.time <= state.timeMax) &&
    active.every((f) => f.value(m) == null || f.value(m) >= state[f.key]));
  // Benchmarks lag a release, so a new model's missing score is unknown, not a fail.
  const newSince = daysAgo(D.newDays);
  const scored = (m) => m.released >= newSince || (state.timeMax <= 0 || m.time != null) && active.every((f) => f.value(m) != null);
  hidden.older = list.filter((m) => !matchesRelease(m));
  hidden.unscored = list.filter((m) => matchesRelease(m) && !scored(m));
  return list.filter((m) => matchesRelease(m) && scored(m));
}
function rows(list = matchingModels()) {
  list.sort((a, b) => b.score - a.score);
  if (state.top) list = list.slice(0, state.top);
  return list.sort((a, b) => {
    for (const { key, desc } of activeSorts()) {
      const sortValue = (value) => {
        if (value == null || !state.multi || key === "effort") return value;
        if (key === "cost") return Number(value.toFixed(value < 0.01 ? 3 : value < 0.1 ? 2 : 1));
        if (key === "time" || key === "threed") return Math.round(value);
        return Math.floor(key === "tb" || ["fcode", "autobench", "no_halluc"].includes(key) ? value * 100 : value);
      };
      const av = sortValue(key === "effort" ? effortValue(a) : a[key]);
      const bv = sortValue(key === "effort" ? effortValue(b) : b[key]);
      if (av == null && bv == null) continue;
      if (av == null) return 1;
      if (bv == null) return -1;
      const delta = (av - bv) * (sortMeta(key).high ? -1 : 1) * (desc ? -1 : 1);
      if (delta) return delta;
    }
    return 0;
  });
}

function tiers(list) {
  const out = {};
  for (const { key, high } of D.metrics) {
    const vals = list.map((m) => m[key]).filter((v) => v != null).sort((a, b) => high ? b - a : a - b);
    if (!vals.length) continue;
    const n = vals.length, q = Math.floor(n * 3 / 10);
    out[key] = { best: vals[0], good: vals[Math.max(0, q - 1)], poor: vals[Math.min(n - 1, n - q)], high };
  }
  return out;
}

const GREEN_FLOOR = { score: 50, tb: 0.60, fcode: 0.45, agentic: 80, autobench: 0.80, threed: 1400, no_halluc: 0.70 };
const WHITE_FLOOR = { score: 40, tb: 0.50, fcode: 0.35, agentic: 70, autobench: 0.60, threed: 1300, no_halluc: 0.50 };
const GREEN_MIN_SPAN = { score: 10, tb: 0.08, fcode: 0.08, agentic: 3, autobench: 0.08, threed: 150, no_halluc: 0.25 };
const GREEN_CEIL = Object.fromEntries(Object.entries(GREEN_FLOOR).map(([k, floor]) => {
  const maxVal = Math.max(...D.models.map((m) => m[k]).filter((v) => v != null), floor);
  return [k, Math.max(floor + GREEN_MIN_SPAN[k], maxVal)];
}));

function scoreRatio(key, v) {
  const floor = GREEN_FLOOR[key];
  if (floor === undefined || v == null || v < floor) return null;
  const span = GREEN_CEIL[key] - floor;
  return span > 0 ? Math.min(1, Math.max(0, (v - floor) / span)) : 1;
}

function scoreStyle(key, v) {
  const r = scoreRatio(key, v);
  if (r === null) return "";
  const pct = Math.round(r * 100);
  return `color:color-mix(in srgb,var(--hi-4-fg) ${pct}%,var(--hi-1-fg))`;
}

function cls(key, v, t) {
  if (v == null) return "none";
  const x = t[key];
  if (key in GREEN_FLOOR) {
    const r = scoreRatio(key, v);
    if (r !== null) {
      const band = r >= 0.75 ? "hi-4" : r >= 0.5 ? "hi-3" : r >= 0.25 ? "hi-2" : "hi-1";
      return x && v === x.best ? `${band} best-mark` : band;
    }
    if (x && v === x.best) return "best-muted";
    if (v >= WHITE_FLOOR[key]) return "";
    if (x && v <= x.poor) return "poor";
    return "";
  }
  if (!x) return "";
  const better = (a, b) => x.high ? a >= b : a <= b;
  if (v === x.best) return "best";
  if (better(v, x.good)) return "good";
  if (!better(v, x.poor) || v === x.poor) return "poor";
  return "";
}

function renderTabs() {
  const tabs = $("tabs");
  tabs.classList.toggle("is-multi", state.makerMulti);
  tabs.innerHTML = Object.entries(D.makers).map(([k, [label, creator]]) => {
    const dot = k === "all" ? "" : `<span class="dot" style="background:${makerVar(creator) || "var(--muted)"}"></span>`;
    const allActive = state.makers.length === 0;
    const on = k === "all" ? allActive : (state.makerMulti ? (allActive || state.makers.includes(k)) : state.makers.includes(k));
    return `<button type="button" data-k="${k}" class="${on ? "on" : ""}" aria-pressed="${on}">${dot}${label}</button>`;
  }).join("");
  $("maker-multi").checked = state.makerMulti;
}

let lastCandidates = [];
function render() {
  const leaderboard = document.querySelector(".leaderboard"), comparison = $("vs-result");
  const scroll = { x: window.scrollX, y: window.scrollY, tableX: leaderboard.scrollLeft, tableY: leaderboard.scrollTop,
    compareX: comparison.scrollLeft, compareY: comparison.scrollTop };
  const focused = document.activeElement;
  const focusHeader = focused?.closest("#head th[data-k]")?.dataset.k, focusKind = focused?.matches(".sort-button") ? ".sort-button" : ".filter-btn";
  for (const col of state.hiddenCols) state[filterKey(col)] = 0;  // a filter never outlives its visible column
  const hidden = { older: [], unscored: [] }, candidates = matchingModels(hidden);
  lastCandidates = candidates;
  const list = rows([...candidates]), t = tiers(list);
  const selected = state.sel != null ? D.models[state.sel] : null;
  const activeModel = list.includes(selected) ? selected : (list[0] ?? null);
  state.sel = activeModel ? modelIndexes.get(activeModel) : null;
  const sorts = activeSorts();
  $("sort-order").textContent = sorts.map(({ key, desc }) => `${sortMeta(key).head} ${sortMeta(key).high !== desc ? "↓" : "↑"}`).join(" › ");
  $("sort-order").title = `Sorted by ${$("sort-order").textContent}`;
  $("multi-sort").checked = state.multi; $("released").value = state.released;
  const reasons = Object.entries(hidden).filter(([, v]) => v.length);
  $("result-count").textContent = $("q").getAttribute("aria-invalid") === "true" ? "Invalid search" : `${list.length}/${D.models.length}` + (reasons.length ? ` (-${reasons.reduce((sum, [, v]) => sum + v.length, 0)})` : "");
  $("result-count").title = `${list.length} / ${D.models.length} models` + (reasons.length ? "\n\n" + reasons.map(([k, v]) => `${k}:\n${v.map((m) => m.name).join("\n")}`).join("\n\n") : "");
  const FUNNEL_ICON = `<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M1 1.5h10L7.2 6v4l-2.4-1.2V6L1 1.5z" fill="currentColor"/></svg>`;
  const funnelBtn = (col, label) => {
    const active = isFiltered(col), expanded = activeFilterCol === col;
    return `<button type="button" class="filter-btn${active ? " active" : ""}" data-filter-col="${col}" aria-haspopup="dialog" aria-expanded="${expanded}" aria-label="Filter ${escapeHTML(label)}" title="Filter ${escapeHTML(label)}">${FUNNEL_ICON}</button>`;
  };
  const visMetrics = visibleMetrics();
  const modelCol = `<th class="model-col"><span class="th-inner"><span>Model</span>${funnelBtn("model", "Model")}</span></th>`;
  const effortCol = (() => {
    const priority = sorts.findIndex((s) => s.key === "effort"), active = priority >= 0, descending = active && EFFORT_META.high !== sorts[priority].desc;
    return `<th data-k="effort" class="effort-col${active ? " sorted" : ""}" aria-sort="${active ? (descending ? "descending" : "ascending") : "none"}"><span class="th-inner"><button class="sort-button" title="${escapeHTML(EFFORT_META.head + " — " + EFFORT_META.help)}">${EFFORT_META.head}<span class="sort-indicator">${active ? (descending ? "↓" : "↑") + (state.multi ? ` ${priority + 1}` : "") : ""}</span></button>${funnelBtn("effort", "Effort")}</span></th>`;
  })();
  $("head").innerHTML = `<th>#</th><th class="main-col" title="Your main model for each maker. Click to set.">M</th>${modelCol}${effortCol}` + visMetrics.map(({ head, key, high }) => {
    const priority = sorts.findIndex((s) => s.key === key), active = priority >= 0, descending = active && high !== sorts[priority].desc;
    const label = shortHead[key] || head;
    return `<th data-k="${key}" class="${active ? "sorted" : ""}" aria-sort="${active ? (descending ? "descending" : "ascending") : "none"}"><span class="th-inner">${funnelBtn(key, head)}<button class="sort-button" title="${escapeHTML(head + " — " + metric(key).help)}">${label}<span class="sort-indicator">${active ? (descending ? "↓" : "↑") + (state.multi ? ` ${priority + 1}` : "") : ""}</span></button></span></th>`;
  }).join("") + `<th class="favorite-heading fav-col" title="Mark favorites.">Fav</th><th class="vs-col" title="Pick 2 to 4 models to compare below. Key: Space on the selected row.">VS</th><th class="hide-col" title="Hide a model. Bring it back in Hidden, above Compare.">Hide</th>`;
  $("body").innerHTML = list.length ? list.map((m, i) => {
    const tone = modelTone(m);
    const { base, effort } = splitModelName(m.name);
    const cells = visMetrics.map(({ key }) => {
      const v = m[key], c = cls(key, v, t), st = scoreStyle(key, v);
      const txt = v == null ? "–" : fmt[key](v);
      const sharedLb = key === "agentic" && v != null && m.lb_shared;
      const sharedDa = key === "threed" && v != null && m.threed_shared;
      const tipParts = [];
      if (v != null && fmtExact[key]) tipParts.push(fmtExact[key](v));
      if (sharedLb) tipParts.push(m.lb_effort ? `Measured at ${m.lb_effort} only; not a score for this effort` : "Model-level LiveBench score (shared across effort levels)");
      if (sharedDa) tipParts.push("Model-level DesignArena 3D score (shared across effort levels)");
      const tip = tipParts.length ? ` title="${escapeHTML(tipParts.join(" · "))}"` : "";
      const styleAttr = st ? ` style="${st}"` : "";
      return `<td class="${key} ${c}"${styleAttr}${tip}>${txt}</td>`;
    }).join("");
    const index = modelIndexes.get(m), isMain = isMainModel(m);
    const checked = state.compare.includes(index), favorited = favorites.has(modelId(m));
    const rowMaker = modelVar(m) || "var(--accent)";
    return `<tr data-i="${index}" tabindex="0" style="--row-maker:${rowMaker}" class="${state.sel === index ? "sel" : ""} ${favorited ? "favorite" : ""}">` +
      `<td class="rank">${i + 1}</td>` +
      `<td class="main-cell"><button type="button" class="main-pin${isMain ? " active" : ""}" data-main="${index}" aria-label="${isMain ? `Unset ${escapeHTML(m.creator)} Main` : `Set ${escapeHTML(m.name)} as ${escapeHTML(m.creator)} Main`}" title="${isMain ? `${escapeHTML(m.creator)} Main model (click to unset)` : `Set as ${escapeHTML(m.creator)} Main model`}">${isMain ? "M" : "·"}</button></td>` +
      `<td class="model ${tone.cls}" style="color:${tone.color}" title="${escapeHTML(m.name)}">${escapeHTML(base)}</td>` +
      `<td class="effort-col">${effortBadgeHTML(effort)}</td>${cells}` +
      `<td class="fav-cell"><input class="favorite-check" type="checkbox" data-favorite="${index}" aria-label="Favorite ${escapeHTML(m.name)}" ${favorited ? "checked" : ""}></td>` +
      `<td class="vs-cell-col"><input class="compare-check" type="checkbox" data-compare="${index}" aria-label="Compare ${escapeHTML(m.name)}" ${checked ? "checked" : ""} ${!checked && state.compare.length >= 4 ? "disabled" : ""}></td>` +
      `<td class="hide-cell"><button type="button" class="hide-btn" data-hide="${index}" aria-label="Hide ${escapeHTML(m.name)}" title="Hide ${escapeHTML(m.name)}">×</button></td></tr>`;
  }).join("") : `<tr><td colspan="${7 + visMetrics.length}" class="empty">No matching models. Lower the minimums or reset filters.</td></tr>`;
  syncColVisibility();
  renderHidden();
  renderDetail(activeModel);
  renderComparison();
  renderRecommendations(candidates);
  saveSettings();
  leaderboard.scrollLeft = scroll.tableX; leaderboard.scrollTop = scroll.tableY;
  comparison.scrollLeft = scroll.compareX; comparison.scrollTop = scroll.compareY;
  if (focusHeader) document.querySelector(`#head th[data-k="${focusHeader}"] ${focusKind}`)?.focus({ preventScroll: true });
  window.scrollTo({ left: scroll.x, top: scroll.y, behavior: "instant" });
}

const HTML_ESCAPE = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => HTML_ESCAPE[character]);
}
function effortBadgeHTML(effort) {
  return effort ? `<span class="effort effort-${effort}">${escapeHTML(effort)}</span>` : `<span class="none">–</span>`;
}
function modelNameHTML(name) {
  const { base, effort } = splitModelName(name);
  return escapeHTML(base) + (effort ? `<span class="effort effort-${effort}">${escapeHTML(effort)}</span>` : "");
}
function appendModelName(el, name) {
  const { base, effort } = splitModelName(name);
  el.textContent = base;
  if (effort) {
    const badge = document.createElement("span");
    badge.className = `effort effort-${effort}`;
    badge.textContent = effort;
    el.append(badge);
  }
}
function selectModel(index) {
  const model = D.models[index];
  if (!model) return;
  state.sel = index;
  for (const row of document.querySelectorAll("#body tr[data-i]")) {
    row.classList.toggle("sel", +row.dataset.i === index);
  }
  renderDetail(model);
  saveSettings();
}
function updateComparisonRows() {
  for (const input of document.querySelectorAll("#body [data-compare]")) {
    input.checked = state.compare.includes(+input.dataset.compare);
    input.disabled = !input.checked && state.compare.length >= 4;
  }
  const container = $("vs-result"), x = container.scrollLeft, y = container.scrollTop;
  renderComparison();
  container.scrollLeft = x; container.scrollTop = y;
  saveSettings();
}
let pendingRender = 0;
function scheduleRender() {
  if (pendingRender) return;
  pendingRender = requestAnimationFrame(() => { pendingRender = 0; render(); });
}

function renderDetail(m) {
  m = m || { name: "No model selected", creator: "" };
  const f = (v, s) => v == null ? "–" : s(v);
  const items = [
    ["In/1M", f(m.price_in, (v) => "$" + v.toFixed(v < 1 ? 2 : 1))], ["Out/1M", f(m.price_out, (v) => "$" + v.toFixed(v < 1 ? 2 : 1))],
    ["Speed", f(m.tps, (v) => v.toFixed(1) + " t/s")], ["TTFT", f(m.ttft, (v) => v.toFixed(1) + "s")],
    ["Context", f(m.context, (v) => (v / 1000).toLocaleString() + "K"), "Maximum context window in tokens."],
  ];
  const modelUrl = m.slug ? `https://artificialanalysis.ai/models/${encodeURIComponent(m.slug)}` : null;
  const idx = modelIndexes.get(m);
  const isMain = isMainModel(m);
  $("detail").innerHTML = `<div class="name" style="color:${modelTone(m).color}"><span>${modelNameHTML(m.name)}</span>` +
    (m.creator ? `<span class="detail-meta">${escapeHTML(m.creator)}</span>` : "") +
    (m.released ? `<span class="detail-pill">${escapeHTML(m.released)}</span>` : "") +
    (m.archived ? `<span class="detail-pill" title="No longer on the leaderboard; these are the last recorded values.">Last values ${escapeHTML(m.archived)}</span>` : "") +
    `<span class="detail-actions">` +
    (idx != null ? `<button type="button" class="detail-main${isMain ? " is-main" : ""}" data-main="${idx}" title="${isMain ? `Unset as ${escapeHTML(m.creator)} Main model.` : `Set as ${escapeHTML(m.creator)} Main model.`}">${isMain ? "M ✓" : "Set M"}</button>` : "") +
    (idx != null ? `<button type="button" class="detail-hide" data-hide="${idx}" title="Hide this model from leaderboard.">Hide</button>` : "") +
    (modelUrl ? `<a class="detail-link" href="${modelUrl}" target="_blank" rel="noopener noreferrer">Model page ↗</a>` : "") +
    `</span></div><div class="detail-kpis">` +
    items.map(([k, v, tip]) => `<div class="kpi"${tip ? ` title="${escapeHTML(tip)}"` : ""}><div class="k">${k}</div><div class="v">${v}</div></div>`).join("") +
    `</div>`;
}

// Differences under this share are noise to a person choosing a model: gray, never red or green.
const CLOSE = 5;
// Past this many percent of extra cost for each percent of score, a gain is no longer a bargain.
const STEEP = 15;
const change = (value, base) => value != null && base > 0 ? (value / base - 1) * 100 : null;
const signed = (pct) => pct == null ? "–" : Math.round(pct) === 0 ? "0%" : `${pct > 0 ? "+" : "−"}${Math.abs(Math.round(pct))}%`;
const changeTone = (pct, high) => pct == null || Math.abs(pct) < CLOSE ? "close" : (pct > 0) === high ? "gain" : "loss";
const cheapest = (models) => models.reduce((best, m) => m.cost > 0 && !(best.cost <= m.cost) ? m : best, models[0]);

// What a dearer pick gives (scores) against what it asks (cost, time), next to the cheapest one.
function tradeOff(model, base) {
  // An Elo has no zero, and a score measured at another effort says nothing about this one: both stay out of the average.
  const scores = visibleMetrics().filter(({ key }) => !["cost", "time", "threed"].includes(key) && !measuredAt(key, model) && !measuredAt(key, base))
    .map(({ head, key }) => ({ head, pct: change(model[key], base[key]) })).filter(({ pct }) => pct != null);
  const score = scores.length ? scores.reduce((sum, { pct }) => sum + pct, 0) / scores.length : null;
  return { scores, score, cost: change(model.cost, base.cost), time: change(model.time, base.time) };
}
function verdict({ score, cost, time }, base) {
  const { base: name, effort } = splitModelName(base.name), keep = effort ? `${name} ${effort}` : name;
  if (score == null) return { tone: "close", title: "No shared scores", note: "Compare cost and time only" };
  if (score <= -CLOSE) return time <= -CLOSE
    ? { tone: "close", title: "Faster, but weaker", note: `${keep} scores higher and costs no more` }
    : { tone: "loss", title: "Not worth it", note: `${keep} scores higher and costs no more` };
  if (score < CLOSE) {
    if (time <= -CLOSE) return { tone: "gain", title: "Same level, faster", note: cost >= CLOSE ? "You pay for speed, not quality" : "Similar cost too" };
    return cost >= CLOSE || time >= CLOSE
      ? { tone: "loss", title: "Not worth it", note: `Same level: stay with ${keep}` }
      : { tone: "close", title: "No real difference", note: "Either one is fine" };
  }
  if (!(cost >= CLOSE)) return { tone: "gain", title: "Clearly better", note: time >= CLOSE ? "Similar cost, but slower" : "Higher scores, similar cost" };
  if (cost / score > STEEP) return { tone: "close", title: "Better, at a steep price", note: `+1% score costs +${(cost / score).toFixed(0)}%` };
  return { tone: "gain", title: "Real step up", note: `+1% score costs +${(cost / score).toFixed(cost / score < 10 ? 1 : 0)}%` };
}
function renderTradeOffs(models, base) {
  const box = $("vs-summary"), others = models.filter((m) => m !== base);
  const rows = others.map((model) => ({ model, trade: tradeOff(model, base) }));
  const scale = Math.max(1, ...rows.flatMap(({ trade }) => [trade.score, trade.cost, trade.time].map((v) => Math.abs(v ?? 0))));
  const nameHTML = (m) => { const { base: name, effort } = splitModelName(m.name); return `${escapeHTML(name)} ${effortBadgeHTML(effort)}`; };
  const bar = (pct, high, title) => `<td title="${escapeHTML(title)}"><div class="trade ${changeTone(pct, high)}"><b>${signed(pct)}</b><span class="vs-track" aria-hidden="true"><span class="vs-fill" style="width:${pct == null ? 0 : Math.max(1.5, Math.abs(pct) / scale * 100).toFixed(1)}%"></span></span></div></td>`;
  box.innerHTML = `<table><thead><tr><th title="Every percent is measured against this one, the cheapest of your picks.">vs ${nameHTML(base)}</th><th title="Average difference of the scores shown below. Left out: 3D and scores measured at another effort.">You get: score</th><th>You pay: cost</th><th>You wait: time</th><th title="Under ${CLOSE}% counts as the same level.">Verdict</th></tr></thead><tbody>` +
    rows.map(({ model, trade }) => {
      const v = verdict(trade, base);
      return `<tr><td title="${escapeHTML(model.name)}" style="color:${modelTone(model).color};font-weight:600">${nameHTML(model)}</td>` +
        bar(trade.score, true, trade.scores.map(({ head, pct }) => `${head} ${signed(pct)}`).join(" · ") || "No shared scores") +
        bar(trade.cost, false, `${fmt.cost(base.cost)} → ${fmt.cost(model.cost)}`) + bar(trade.time, false, `${fmt.time(base.time)} → ${fmt.time(model.time)}`) +
        `<td class="verdict" title="${escapeHTML(`${v.title}. ${v.note}`)}"><b class="${v.tone}">${escapeHTML(v.title)}</b><small>${escapeHTML(v.note)}</small></td></tr>`;
    }).join("") + "</tbody></table>";
}

function renderComparison() {
  const mains = mainModelIndices();
  // Models keep the order they were picked in; efforts of one model stand together, low to max.
  const picked = state.compare.map((i) => D.models[i]).filter(Boolean);
  const line = (m) => picked.findIndex((p) => p.creator === m.creator && splitModelName(p.name).base === splitModelName(m.name).base);
  const models = [...picked].sort((a, b) => line(a) - line(b) || (effortValue(a) ?? -1) - (effortValue(b) ?? -1));
  const container = $("vs-result");
  container.replaceChildren();
  const compareMainsBtn = $("compare-mains");
  compareMainsBtn.disabled = mains.length < 2;
  compareMainsBtn.textContent = mains.length ? `VS Mains (${mains.length})` : "VS Mains";
  $("compare-count").textContent = `${models.length} / 4`;
  $("jump-compare").textContent = `VS ${models.length}/4 ↓`;
  $("jump-compare").hidden = models.length === 0;
  $("jump-compare").disabled = models.length < 2;
  renderClearFavorites();
  $("clear-compare").disabled = state.compare.length === 0;
  container.classList.toggle("is-empty", models.length < 2);
  $("vs-summary").hidden = $("vs-legend").hidden = models.length < 2;
  if (models.length < 2) {
    const message = document.createElement("div"); message.className = "empty";
    message.textContent = models.length ? `${models[0].name} selected. Check another model.` : "Check 2 to 4 models in the VS column to compare.";
    container.append(message); return;
  }
  const base = cheapest(models);
  renderTradeOffs(models, base);
  const table = document.createElement("table");
  const header = table.createTHead().insertRow();
  const label = document.createElement("th"); label.textContent = "Metric"; header.append(label);
  for (const model of models) {
    const th = document.createElement("th");
    const rowMaker = modelVar(model) || "var(--accent)";
    th.style.setProperty("--row-maker", rowMaker);
    appendModelName(th, model.name);
    if (isMainModel(model)) {
      const tag = document.createElement("span"); tag.className = "main-badge"; tag.textContent = "M";
      tag.title = `${model.creator} Main model`;
      th.append(tag);
    }
    th.title = model.name;
    th.style.color = modelTone(model).color; header.append(th);
    th.style.width = `${models.length < 4 ? 205 : 183}px`;
    if (model === base) continue;
    const diff = document.createElement("th"); diff.className = "vs-diff"; diff.textContent = "Diff"; diff.title = `${model.name} against ${base.name}`;
    header.append(diff);
  }
  table.style.width = `${[...header.cells].reduce((sum, th) => sum + (parseInt(th.style.width) || (th.className ? 67 : 104)), 0)}px`;
  const body = table.createTBody();
  for (const { head, key, high } of visibleMetrics()) {
    const row = body.insertRow(); const label = row.insertCell();
    label.innerHTML = `${escapeHTML(head)}<span class="vs-dir" aria-hidden="true">${high ? "↑" : "↓"}</span>`;
    label.title = metric(key).help;
    const values = models.map((m) => m[key]).filter((v) => v != null);
    const ranked = [...new Set(values)].sort((a, b) => high ? b - a : a - b);
    const maxVal = values.length ? Math.max(...values) : null;
    const minVal = values.length ? Math.min(...values) : null;
    const spread = maxVal != null ? maxVal - minVal : 0;
    const floor = maxVal != null && high ? Math.max(0, maxVal - Math.max(spread * 1.8, maxVal * 0.60)) : 0;
    const displayVals = new Set(values.map((v) => fmt[key](v)));
    const useExact = Boolean(fmtExact[key]) && ranked.length > 1 && displayVals.size < ranked.length;
    // The metric's name stands out only where the picks really differ, so the eye finds those rows first.
    const spreadPct = ranked.length > 1 ? Math.abs(change(ranked.at(-1), ranked[0]) ?? 100) : 0;
    row.className = spreadPct >= CLOSE ? "differs" : "";
    const fastest = key === "time" ? Math.min(...values) : null;
    for (const model of models) {
      const value = model[key], cell = row.insertCell();
      const shared = value != null && ((key === "agentic" && model.lb_shared) || (key === "threed" && model.threed_shared));
      const text = value == null ? "–" : (useExact ? fmtExact[key](value) : fmt[key](value));
      if (value == null) {
        cell.textContent = text;
        cell.title = "No data";
      } else {
        const pct = maxVal != null && maxVal > floor ? Math.max(10, Math.min(100, ((value - floor) / (maxVal - floor)) * 100)) : 100;
        const wrap = document.createElement("div"); wrap.className = "vs-cell";
        const valEl = document.createElement("span"); valEl.className = "vs-val"; valEl.textContent = text;
        if (measuredAt(key, model)) {
          const tag = document.createElement("span"); tag.className = "shared-mark"; tag.textContent = measuredAt(key, model); valEl.prepend(tag);
        }
        const track = document.createElement("span"); track.className = "vs-track"; track.setAttribute("aria-hidden", "true");
        const fill = document.createElement("span"); fill.className = "vs-fill"; fill.style.width = `${pct.toFixed(1)}%`;
        track.append(fill); wrap.append(valEl, track); cell.append(wrap);
        if (ranked.length === 1) cell.title = values.length > 1 ? "Tie among available values" : "Only available value";
        else {
          const rank = ranked.indexOf(value);
          // Same green, weaker the further behind: one point is barely visible, a real gap is.
          const gap = Math.abs(change(value, ranked[0]) ?? 100);
          cell.className = rank === 0 && spreadPct >= CLOSE ? "grade top" : "grade";
          cell.style.setProperty("--s", `${Math.round(100 * (1 - Math.min(1, gap / (high ? 25 : 100)) ** .7))}%`);
          cell.title = `Rank ${rank + 1} of ${ranked.length}`;
          if (values.filter((v) => v === value).length > 1) cell.title += " · Tie";
        }
      }
      if (shared) cell.title += measuredAt(key, model) ? ` · Measured at ${model.lb_effort} only` : " · Model-level score (shared across efforts)";
      if (key === "time" && value != null && fastest > 0 && value > fastest) {
        cell.title += ` · ${((value / fastest - 1) * 100).toFixed(1)}% slower than fastest`;
      }
      if (value != null) cell.setAttribute("aria-label", `${text}, ${cell.title}`);
      if (model === base) continue;
      const elsewhere = measuredAt(key, model) || measuredAt(key, base);
      const delta = key === "threed" || elsewhere ? null : change(value, base[key]);
      const diff = row.insertCell();
      diff.className = `vs-diff ${changeTone(delta, high)}`;
      diff.textContent = delta == null ? "" : signed(delta);
      diff.title = delta != null ? `Against ${base.name}` : elsewhere ? `Not compared: measured at ${elsewhere} only` : key === "threed" ? "Not compared: an Elo has no zero to take a percent of" : "No data to compare";
    }
  }
  container.append(table);
}

function recommended(models) {
  const eligible = models.filter((m) => Number.isFinite(m.cost) && m.cost > 0 && Number.isFinite(m.time) && m.time > 0);
  if (!eligible.length) return [];
  const minCost = Math.min(...eligible.map((m) => m.cost));
  const minTime = Math.min(...eligible.map((m) => m.time));
  const weight = state.costWeight / 100;
  return eligible.map((model) => ({ model, value: 100 / (weight * model.cost / minCost + (1 - weight) * (model.time / minTime) ** 1.5) }))
    .sort((a, b) => b.value - a.value || a.model.cost - b.model.cost || a.model.time - b.model.time);
}

const shortHead = { score: "Intelli", tb: "Term", fcode: "FrCode", agentic: "Agent", autobench: "AutoB", no_halluc: "No-Hal" };
let recommendationCache;
function renderRecommendations(models = matchingModels()) {
  // Cost and time decide the ranking, so they always show; the other columns follow the table above.
  const metrics = [metric("cost"), metric("time"), ...visibleMetrics().filter(({ key }) => key !== "cost" && key !== "time")];
  const columns = metrics.map(({ key }) => key).join();
  if (recommendationCache && recommendationCache.weight === state.costWeight && recommendationCache.columns === columns &&
      models.length === recommendationCache.models.length &&
      models.every((model, i) => model === recommendationCache.models[i])) return;
  recommendationCache = { weight: state.costWeight, columns, models: [...models] };
  const ranked = recommended(models);
  const slider = $("cost-weight");
  slider.value = String(state.costWeight);
  slider.style.setProperty("--pct", `${state.costWeight}%`);
  $("cost-share").textContent = `${state.costWeight}%`;
  $("time-share").textContent = `${100 - state.costWeight}%`;
  const missing = models.length - ranked.length;
  $("recommendation-summary").textContent = `Top ${Math.min(5, ranked.length)} of ${ranked.length} by cost and time` + (missing ? ` · ${missing} without data` : "");
  const container = $("recommendations-result");
  container.replaceChildren();
  container.classList.toggle("is-empty", !ranked.length);
  if (!ranked.length) {
    const empty = document.createElement("div"); empty.className = "empty";
    empty.textContent = "No matching models with valid cost and time. Adjust the filters.";
    container.append(empty); return;
  }
  const table = document.createElement("table"), header = table.createTHead().insertRow();
  for (const name of ["#", "Model", "Effort", ...metrics, "Value"]) {
    const th = document.createElement("th"); th.textContent = shortHead[name.key] ?? name.head ?? name;
    if (name.help) th.title = name.help;
    if (name === "Value") th.title = "Cost/time efficiency; higher is better. Slow responses are penalized.";
    header.append(th);
  }
  const body = table.createTBody();
  ranked.slice(0, 5).forEach(({ model, value }, index) => {
    const row = body.insertRow();
    const { base, effort } = splitModelName(model.name);
    for (const [column, text] of [String(index + 1), base, effort || "", ...metrics.map(({ key }) => model[key] == null ? "–" : fmt[key](model[key])), value.toFixed(1)].entries()) {
      const cell = row.insertCell();
      if (column === 1) {
        const tone = modelTone(model);
        cell.className = `model ${tone.cls}`.trim();
        cell.style.color = tone.color;
        cell.title = model.name;
        cell.textContent = base;
      } else if (column === 2) {
        cell.className = "effort-col";
        cell.innerHTML = effortBadgeHTML(effort);
      } else {
        const isValue = column === metrics.length + 3;
        if (isValue) cell.innerHTML = `<div class="value-cell"><span class="vs-track"><span class="vs-fill" style="width:${value / ranked[0].value * 100}%"></span></span><b>${text}</b></div>`;
        else cell.textContent = text;
        const at = measuredAt(metrics[column - 3]?.key, model);
        if (at) cell.title = `Measured at ${at} only`;
        if (isValue && value === ranked[0].value) cell.className = "winner";
      }
    }
  });
  container.append(table);
}

$("cost-weight").addEventListener("input", (e) => {
  state.costWeight = Number(e.target.value); renderRecommendations(lastCandidates);
});
$("cost-weight").addEventListener("change", () => saveSettings());

$("compare-mains").addEventListener("click", () => {
  const mains = mainModelIndices().slice(0, 4);
  if (mains.length < 2) return;
  state.compare = mains;
  updateComparisonRows();
});
$("clear-compare").addEventListener("click", () => { state.compare = []; updateComparisonRows(); });
$("clear-favorites").addEventListener("click", () => {
  favorites.clear(); saveFavorites(); updateFavoriteRows();
});
$("jump-compare").addEventListener("click", () => {
  const section = document.querySelector(".comparison");
  section.scrollIntoView({ behavior: "instant", block: "start" });
  section.focus({ preventScroll: true });
});
$("body").addEventListener("change", (e) => {
  const favorite = e.target.closest("[data-favorite]");
  if (favorite) {
    const index = +favorite.dataset.favorite;
    toggleFavorite(index, favorite.checked);
    updateFavoriteRows();
    return;
  }
  const input = e.target.closest("[data-compare]"); if (!input) return;
  const index = +input.dataset.compare;
  if (input.checked && state.compare.length < 4) state.compare.push(index);
  else state.compare = state.compare.filter((i) => i !== index);
  updateComparisonRows();
});

$("tabs").addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (!b) return;
  const k = b.dataset.k;
  if (k === "all") {
    state.makers = [];
  } else if (state.makerMulti) {
    const current = state.makers.length === 0 ? [...MAKER_KEYS] : state.makers;
    const next = current.includes(k) ? current.filter((x) => x !== k) : [...current, k];
    state.makers = (next.length === 0 || next.length === MAKER_KEYS.length) ? [] : next;
  } else {
    state.makers = state.makers.length === 1 && state.makers[0] === k ? [] : [k];
  }
  state.maker = state.makers.length === 1 ? state.makers[0] : "all";
  state.sel = null; renderTabs(); render();
});
$("maker-multi").addEventListener("change", (e) => {
  state.makerMulti = e.target.checked;
  if (!state.makerMulti && state.makers.length > 1) state.makers = [state.makers[0]];
  state.maker = state.makers.length === 1 ? state.makers[0] : "all";
  state.sel = null; renderTabs(); render();
});
const filterPopover = $("col-filter-popover");
let activeFilterCol = null;
function closeColFilter(restoreFocus = false) {
  const prev = activeFilterCol;
  activeFilterCol = null;
  filterPopover.hidden = true;
  if (prev) {
    const btn = document.querySelector(`#head [data-filter-col="${prev}"]`);
    if (btn) { btn.setAttribute("aria-expanded", "false"); if (restoreFocus) btn.focus(); }
  }
}
function positionColFilter(anchor) {
  const rect = anchor.getBoundingClientRect();
  filterPopover.style.left = "0px";
  filterPopover.style.top = `${Math.min(rect.bottom + 6, window.innerHeight - 120)}px`;
  filterPopover.hidden = false;
  const popRect = filterPopover.getBoundingClientRect();
  const left = Math.max(8, Math.min(rect.right - popRect.width, window.innerWidth - popRect.width - 8));
  filterPopover.style.left = `${left}px`;
}
function openColFilter(col, anchor) {
  if (activeFilterCol === col && !filterPopover.hidden) { closeColFilter(true); return; }
  setPresetsOpen(false);
 
  setColsOpen(false);
  activeFilterCol = col;
  filterPopover.replaceChildren();
  const head = document.createElement("div"); head.className = "col-filter-head";
  const titles = { model: "Filter Model", effort: "Filter Effort", cost: "Max Cost", time: "Max Time", score: "Min Intelli", tb: "Min Term", fcode: "Min FrontierCode", agentic: "Min Agentic", autobench: "Min AutomationBench", threed: "Min 3D", no_halluc: "Min No-Halluc" };
  const title = document.createElement("span"); title.textContent = titles[col] || "Filter";
  const clear = document.createElement("button"); clear.type = "button"; clear.className = "col-filter-clear"; clear.textContent = "Clear";
  head.append(title, clear);
  filterPopover.append(head);

  if (col === "model") {
    const input = document.createElement("input");
    input.type = "search"; input.placeholder = "Search or regex"; input.value = state.q;
    input.setAttribute("aria-label", "Filter model name or creator");
    input.addEventListener("input", () => { state.q = input.value; $("q").value = state.q; scheduleRender(); });
    clear.addEventListener("click", () => { state.q = ""; $("q").value = ""; input.value = ""; state.sel = null; render(); input.focus(); });
    filterPopover.append(input);
    positionColFilter(anchor);
    input.focus();
  } else if (col === "effort") {
    const wrap = document.createElement("div"); wrap.className = "col-filter-checks";
    const selectAllLabel = document.createElement("label"); selectAllLabel.className = "col-filter-check select-all";
    const selectAll = document.createElement("input"); selectAll.type = "checkbox";
    const selectAllText = document.createElement("span"); selectAllText.textContent = "Select all";
    selectAllLabel.append(selectAll, selectAllText);
    wrap.append(selectAllLabel);

    const itemBoxes = new Map();
    const syncUI = (nonePending = false) => {
      const allSelected = !nonePending && (state.efforts.length === 0 || state.efforts.length === EFFORT_FILTER_KEYS.length);
      const checkedSet = allSelected ? new Set(EFFORT_FILTER_KEYS) : new Set(nonePending ? [] : state.efforts);
      for (const [k, cb] of itemBoxes) cb.checked = checkedSet.has(k);
      selectAll.checked = allSelected;
      selectAll.indeterminate = !allSelected && checkedSet.size > 0;
    };
    const commit = (next) => {
      state.efforts = next.length === EFFORT_FILTER_KEYS.length ? [] : next;
      state.sel = null;
      render();
    };
    selectAll.addEventListener("change", () => {
      if (selectAll.checked) {
        syncUI(false);
        commit([]);
      } else {
        syncUI(true);
      }
    });
    for (const key of EFFORT_FILTER_KEYS) {
      const label = document.createElement("label"); label.className = "col-filter-check";
      const cb = document.createElement("input"); cb.type = "checkbox";
      itemBoxes.set(key, cb);
      cb.addEventListener("change", () => {
        const next = EFFORT_FILTER_KEYS.filter((k) => itemBoxes.get(k).checked);
        if (next.length === 0) {
          syncUI(true);
          return;
        }
        commit(next);
        syncUI(false);
      });
      const text = document.createElement("span");
      text.className = `effort effort-${key}`; text.textContent = key;
      label.append(cb, text);
      wrap.append(label);
    }
    syncUI(false);
    clear.addEventListener("click", () => {
      commit([]);
      syncUI(false);
    });
    filterPopover.append(wrap);
    positionColFilter(anchor);
  } else if (col === "cost" || col === "time") {
    const key = col === "cost" ? "costMax" : "timeMax";
    const opts = col === "cost" ? COST_MAX_OPTIONS : TIME_MAX_OPTIONS;
    const select = document.createElement("select");
    select.setAttribute("aria-label", titles[col]);
    for (const v of opts) select.add(new Option(v === 0 ? "Any" : (col === "cost" ? `≤ $${v}` : `≤ ${v}s`), String(v)));
    select.value = String(state[key]);
    select.addEventListener("change", () => { state[key] = Number(select.value); state.sel = null; render(); });
    clear.addEventListener("click", () => { state[key] = 0; select.value = "0"; state.sel = null; render(); });
    filterPopover.append(select);
    positionColFilter(anchor);
    select.focus();
  } else {
    const minCfg = minimumFor(col);
    if (!minCfg) return;
    const select = document.createElement("select");
    select.disabled = !minCfg.available;
    select.setAttribute("aria-label", titles[col]);
    for (const v of minCfg.options) select.add(new Option(v === 0 ? "Any" : `≥ ${v}`, String(v)));
    select.value = String(state[minCfg.key]);
    const applyMin = (val) => { state[minCfg.key] = val; state.sel = null; render(); };
    select.addEventListener("change", () => applyMin(Number(select.value)));
    clear.addEventListener("click", () => { select.value = "0"; applyMin(0); });
    filterPopover.append(select);
    positionColFilter(anchor);
    select.focus();
  }
  if (ALL_METRIC_KEYS.includes(col)) {
    const hide = document.createElement("button"); hide.type = "button"; hide.className = "col-filter-hide";
    hide.textContent = "Hide column"; hide.disabled = visibleMetrics().length <= 1;
    hide.addEventListener("click", () => {
      const filtered = state[filterKey(col)] > 0;
      state.hiddenCols = [...state.hiddenCols, col];
      closeColFilter(); render();
      settingsFeedback("cols-trigger", `Hidden column: ${metric(col).head}${filtered ? " and its filter" : ""} · bring it back in Columns`);
    });
    filterPopover.append(hide);
    positionColFilter(anchor);
  }
  for (const btn of document.querySelectorAll("#head [data-filter-col]")) {
    btn.setAttribute("aria-expanded", String(btn.dataset.filterCol === activeFilterCol));
  }
}
$("head").addEventListener("click", (e) => {
  const funnel = e.target.closest(".model-col")?.querySelector("[data-filter-col]") ?? e.target.closest("[data-filter-col]");
  if (funnel) { e.stopPropagation(); openColFilter(funnel.dataset.filterCol, funnel); return; }
  const name = e.target.closest(".sort-button");
  if (!name || !filterPopover.hidden) return;  // with a filter menu open, a click elsewhere only closes it
  const k = name.closest("th").dataset.k;
  if (state.multi) {
    const existing = state.sortKeys.find((s) => s.key === k);
    if (existing) existing.desc = !existing.desc;
    else state.sortKeys.push({ key: k, desc: false });
    state.sort = state.sortKeys[0].key; state.desc = state.sortKeys[0].desc;
  } else { state.desc = state.sort === k ? !state.desc : false; state.sort = k; }
  render();
});
document.addEventListener("click", (e) => {
  if (!filterPopover.hidden && !e.target.closest("#col-filter-popover, [data-filter-col]")) closeColFilter();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !filterPopover.hidden) closeColFilter(true);
});
window.addEventListener("resize", () => { if (!filterPopover.hidden) closeColFilter(); });
$("multi-sort").addEventListener("change", (e) => {
  state.multi = e.target.checked;
  state.sortKeys = [{ key: state.sort, desc: state.desc }]; render();
});
$("body").addEventListener("click", (e) => {
  const mainBtn = e.target.closest("[data-main]");
  if (mainBtn) { e.stopPropagation(); toggleMainModel(+mainBtn.dataset.main); return; }
  const hideBtn = e.target.closest("[data-hide]");
  if (hideBtn) { e.stopPropagation(); hideModel(+hideBtn.dataset.hide); return; }
  if (e.target.closest("[data-compare], [data-favorite]")) return;
  const tr = e.target.closest("tr[data-i]"); if (!tr) return;
  selectModel(+tr.dataset.i);
});
$("detail").addEventListener("click", (e) => {
  const mainBtn = e.target.closest("[data-main]");
  if (mainBtn) { toggleMainModel(+mainBtn.dataset.main); return; }
  const hideBtn = e.target.closest("[data-hide]");
  if (hideBtn) hideModel(+hideBtn.dataset.hide);
});
// ↑ ↓ move the selection, Space toggles VS. Works from the table, or right after a reload with nothing focused.
document.addEventListener("keydown", (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey || !filterPopover.hidden) return;
  const step = { ArrowUp: -1, ArrowDown: 1 }[e.key], onRow = e.target.matches("body, .leaderboard, tr[data-i]");
  if (step ? !onRow && !e.target.closest(".leaderboard") : !onRow || !["Enter", " "].includes(e.key)) return;
  const list = [...document.querySelectorAll("#body tr[data-i]")];
  const current = e.target.closest("tr[data-i]") ?? document.querySelector("#body tr.sel");
  const row = list[Math.min(Math.max(list.indexOf(current) + (step ?? 0), 0), list.length - 1)];
  if (!row) return;
  e.preventDefault();
  selectModel(+row.dataset.i);
  row.focus({ preventScroll: true }); row.scrollIntoView({ block: "nearest" });
  if (e.key !== " " || e.repeat) return;
  const vs = row.querySelector("[data-compare]");
  if (vs.disabled) settingsFeedback(null, "VS is full (4 of 4)", true); else vs.click();
});
$("released").addEventListener("change", (e) => { state.released = e.target.value; state.sel = null; render(); });
$("top").addEventListener("change", (e) => { state.top = +e.target.value; render(); });
$("q").addEventListener("input", (e) => { state.q = e.target.value; scheduleRender(); });
$("clear-filters").addEventListener("click", () => {
  state.efforts = [];
  for (const col of ALL_METRIC_KEYS) state[filterKey(col)] = 0;
  state.sel = null;
  render();
  settingsFeedback("clear-filters", "Column filters cleared");
});
const PRESETS_KEY = "ai-analysis.presets.v1";
const BUILTIN_PRESETS = [];
const DEFAULT_STATE = { maker: "all", makers: [], makerMulti: false, top: 20, q: "", min: 40, terminalMin: 0, fcodeMin: 0, agenticMin: 0, autobenchMin: 0, threedMin: 0, noHallucMin: 0, hiddenCols: [], colOrder: [], efforts: [], costMax: 0, timeMax: 0, released: "latest", sort: "cost", desc: false, sel: null, compare: [], multi: false, sortKeys: [{ key: "cost", desc: false }], costWeight: 60 };
function loadPresets() {
  try {
    const raw = JSON.parse(localStorage.getItem(PRESETS_KEY));
    if (!Array.isArray(raw)) return [];
    return raw.filter((p) => p && typeof p.name === "string" && p.name.trim() && p.settings && typeof p.settings === "object")
      .map((p) => ({ name: p.name.trim(), settings: p.settings, favorites: Array.isArray(p.favorites) ? p.favorites.filter((id) => typeof id === "string") : [],
        // Presets saved before these existed lack them; loading one then leaves the current lists alone.
        ...(Array.isArray(p.hidden) && { hidden: p.hidden.filter((id) => typeof id === "string") }),
        ...(p.mains && typeof p.mains === "object" && !Array.isArray(p.mains) && { mains: Object.fromEntries(Object.entries(p.mains).filter(([, id]) => typeof id === "string")) }) }));
  } catch { return []; }
}
const presetEntry = (name) => ({ name, settings: { ...settingsSnapshot(), compare: [] }, favorites: [...favorites], hidden: [...hiddenModels], mains: Object.fromEntries(mainModels) });
function savePresets(list) {
  localStorage.setItem(PRESETS_KEY, JSON.stringify(list));
}
function presetSummary(p) {
  const s = p.settings || {};
  const parts = [];
  if (Array.isArray(s.makers) && s.makers.length) parts.push(s.makers.map((k) => D.makers[k]?.[0] || k).join("+"));
  else if (s.maker && s.maker !== "all") parts.push(D.makers[s.maker]?.[0] || s.maker);
  if (Array.isArray(s.efforts) && s.efforts.length) parts.push(`Effort(${s.efforts.length})`);
  if (s.min > 0) parts.push(`Intelli≥${s.min}`);
  if (s.terminalMin > 0) parts.push(`Term≥${s.terminalMin}`);
  if (s.fcodeMin > 0) parts.push(`FrCode≥${s.fcodeMin}`);
  if (s.agenticMin > 0) parts.push(`Agent≥${s.agenticMin}`);
  if (s.autobenchMin > 0) parts.push(`AutoB≥${s.autobenchMin}`);
  if (s.threedMin > 0) parts.push(`3D≥${s.threedMin}`);
  if (s.noHallucMin > 0) parts.push(`No-Hal≥${s.noHallucMin}`);
  if (Array.isArray(s.hiddenCols) && customHidden(s.hiddenCols)) parts.push(`Cols:${ALL_METRIC_KEYS.length - s.hiddenCols.length}/${ALL_METRIC_KEYS.length}`);
  else if (Array.isArray(s.colOrder) && s.colOrder.length) parts.push("Cols:custom");
  if (s.costMax > 0) parts.push(`Cost≤$${s.costMax}`);
  if (s.timeMax > 0) parts.push(`Time≤${s.timeMax}s`);
  if (s.released && s.released !== "latest") parts.push({ all: "Rel:All", prev: "+Prev" }[s.released] ?? `${s.released}m`);
  if (s.sort) parts.push(`Sort:${sortMeta(s.sort)?.head || s.sort}`);
  if (p.favorites?.length) parts.push(`Fav:${p.favorites.length}`);
  if (p.hidden?.length) parts.push(`Hidden:${p.hidden.length}`);
  return parts.length ? parts.join(" · ") : "Default view";
}
function applySnapshot(snapshotJson, favList = null) {
  Object.assign(state, { ...DEFAULT_STATE, makers: [], hiddenCols: [...DEFAULT_HIDDEN], colOrder: [], efforts: [], compare: [], sortKeys: [{ key: "cost", desc: false }] });
  closeColFilter();
  restoreSettings(snapshotJson, false);
  if (Array.isArray(favList)) {
    favorites.clear();
    for (const id of favList) if (typeof id === "string") favorites.add(id);
    saveFavorites();
  }
  state.compare = []; state.sel = null;
  const top = $("top");
  if (![...top.options].some((o) => +o.value === state.top)) top.add(new Option(state.top === 0 ? "All" : String(state.top), state.top));
  top.value = String(state.top);
  $("q").value = state.q;
  renderTabs(); render();
}
const presetsMenu = $("presets-menu"), presetsTrigger = $("presets-trigger"), presetsPopover = $("presets-popover");
let activePresetName = null;
function setPresetsOpen(open, restoreFocus = false) {
  if (open) { closeColFilter(); setColsOpen(false); }
  presetsPopover.hidden = !open;
  presetsTrigger.setAttribute("aria-expanded", String(open));
  if (open) {
    renderPresetsPopover();
    const input = $("preset-name");
    if (input) { input.focus(); input.select(); }
  } else if (restoreFocus) {
    presetsTrigger.focus();
  }
}
function applyPreset(preset) {
  if (preset.hidden) { hiddenModels.clear(); for (const id of preset.hidden) hiddenModels.add(id); saveHidden(); }
  if (preset.mains) { mainModels.clear(); for (const [creator, id] of Object.entries(preset.mains)) mainModels.set(creator, id); saveMain(); }
  activePresetName = preset.name;
  applySnapshot(JSON.stringify(preset.settings), preset.favorites);
  setPresetsOpen(false);
  settingsFeedback("presets-trigger", `Loaded preset "${preset.name}"`);
}
function renderPresetsPopover() {
  presetsPopover.replaceChildren();
  const userPresets = loadPresets();
  const userNames = new Set(userPresets.map((p) => p.name.toLowerCase()));
  const form = document.createElement("form"); form.className = "preset-form";
  const input = document.createElement("input");
  input.id = "preset-name"; input.type = "text"; input.maxLength = 40;
  input.placeholder = "Preset name"; input.setAttribute("aria-label", "Preset name");
  if (activePresetName && userNames.has(activePresetName.toLowerCase())) input.value = activePresetName;
  const saveBtn = document.createElement("button");
  saveBtn.type = "submit"; saveBtn.className = "quiet-button";
  const syncSaveLabel = () => {
    const exists = userNames.has(input.value.trim().toLowerCase());
    saveBtn.textContent = exists ? "Overwrite" : "Save";
  };
  syncSaveLabel();
  input.addEventListener("input", syncSaveLabel);
  form.append(input, saveBtn);
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const name = input.value.trim();
    if (!name) { input.focus(); return; }
    const next = loadPresets();
    const entry = presetEntry(name);
    const idx = next.findIndex((p) => p.name.toLowerCase() === name.toLowerCase());
    if (idx >= 0) next[idx] = entry;
    else next.unshift(entry);
    try {
      savePresets(next);
      activePresetName = name;
      renderPresetsPopover();
      settingsFeedback("presets-trigger", idx >= 0 ? `Overwrote preset "${name}"` : `Saved preset "${name}"`);
    } catch { settingsFeedback("presets-trigger", "Could not save preset in this browser.", true); }
  });
  presetsPopover.append(form);

  const allPresets = [...userPresets, ...BUILTIN_PRESETS.filter((p) => !userNames.has(p.name.toLowerCase()))];
  if (!allPresets.length) {
    const empty = document.createElement("div"); empty.className = "preset-empty";
    empty.textContent = "No saved presets yet.";
    presetsPopover.append(empty);
  } else {
    const list = document.createElement("div"); list.className = "preset-list";
    for (const preset of allPresets) {
      const item = document.createElement("div");
      item.className = "preset-item" + (activePresetName === preset.name ? " active" : "");
      const applyBtn = document.createElement("button");
      applyBtn.type = "button"; applyBtn.className = "preset-apply";
      const titleEl = document.createElement("strong");
      titleEl.textContent = preset.name;
      if (preset.builtin) {
        const tag = document.createElement("span"); tag.className = "preset-tag"; tag.textContent = "Built-in";
        titleEl.append(tag);
      }
      const subEl = document.createElement("small"); subEl.textContent = presetSummary(preset);
      applyBtn.append(titleEl, subEl);
      applyBtn.title = presetSummary(preset);
      applyBtn.addEventListener("click", () => applyPreset(preset));
      item.append(applyBtn);

      if (!preset.builtin) {
        const updateBtn = document.createElement("button");
        updateBtn.type = "button"; updateBtn.className = "preset-icon-btn";
        updateBtn.textContent = "↻"; updateBtn.title = `Overwrite "${preset.name}" with current view`;
        updateBtn.setAttribute("aria-label", `Update preset ${preset.name}`);
        updateBtn.addEventListener("click", () => {
          const next = loadPresets().map((p) => p.name === preset.name ? presetEntry(p.name) : p);
          try {
            savePresets(next);
            activePresetName = preset.name;
            renderPresetsPopover();
            settingsFeedback("presets-trigger", `Updated preset "${preset.name}"`);
          } catch { settingsFeedback("presets-trigger", "Could not update preset.", true); }
        });

        const delBtn = document.createElement("button");
        delBtn.type = "button"; delBtn.className = "preset-icon-btn del";
        delBtn.textContent = "×"; delBtn.title = `Delete "${preset.name}"`;
        delBtn.setAttribute("aria-label", `Delete preset ${preset.name}`);
        delBtn.addEventListener("click", () => {
          const next = loadPresets().filter((p) => p.name !== preset.name);
          try {
            savePresets(next);
            if (activePresetName === preset.name) activePresetName = null;
            renderPresetsPopover();
            settingsFeedback("presets-trigger", `Deleted preset "${preset.name}"`);
          } catch { settingsFeedback("presets-trigger", "Could not delete preset.", true); }
        });
        item.append(updateBtn, delBtn);
      }
      list.append(item);
    }
    presetsPopover.append(list);
  }
  const footer = document.createElement("div"); footer.className = "preset-footer";
  const saveDefBtn = document.createElement("button");
  saveDefBtn.type = "button"; saveDefBtn.id = "save-defaults"; saveDefBtn.className = "quiet-button";
  saveDefBtn.textContent = "Save as Reset default";
  saveDefBtn.title = "Save current filters, sort, and favorites as what the top Reset button restores.";
  saveDefBtn.addEventListener("click", () => {
    try {
      localStorage.setItem(DEFAULT_KEY, JSON.stringify({ ...settingsSnapshot(), favorites: [...favorites], compare: [] }));
      setPresetsOpen(false);
      settingsFeedback("presets-trigger", "Defaults saved");
    } catch { settingsFeedback("presets-trigger", "Could not save defaults in this browser.", true); }
  });
  footer.append(saveDefBtn);
  presetsPopover.append(footer);
}
const colsTrigger = $("cols-trigger"), colsPopover = $("cols-popover");
function syncColVisibility() {
  const filtered = ["effort", ...ALL_METRIC_KEYS].filter(isFiltered), clearFilters = $("clear-filters");
  clearFilters.disabled = !filtered.length;
  clearFilters.textContent = filtered.length ? `Filters ${filtered.length} ×` : "Filters 0";
  clearFilters.title = filtered.length ? `Clear column filters: ${filtered.map((col) => sortMeta(col).head).join(", ")}` : "No column filters. Set them with the funnels in the table header.";
  const vis = ALL_METRIC_KEYS.length - state.hiddenCols.length;
  colsTrigger.textContent = customHidden(state.hiddenCols) ? `Columns ${vis}/${ALL_METRIC_KEYS.length}` : "Columns";
  colsTrigger.classList.toggle("has-hidden", customHidden(state.hiddenCols) || state.colOrder.length > 0);
}
function setColsOpen(open, returnFocus = false) {
  if (open) { closeColFilter(); setPresetsOpen(false); }
  colsPopover.hidden = !open;
  colsTrigger.setAttribute("aria-expanded", String(open));
  if (open) renderColsPopover();
  else if (returnFocus) colsTrigger.focus();
}
function moveCol(fromKey, toIndex) {
  const order = [...(state.colOrder.length ? state.colOrder : ALL_METRIC_KEYS)];
  const fromIndex = order.indexOf(fromKey);
  if (fromIndex < 0 || toIndex < 0 || toIndex >= order.length || fromIndex === toIndex) return;
  order.splice(fromIndex, 1);
  order.splice(toIndex, 0, fromKey);
  state.colOrder = normalizeColOrder(order);
  render();
  renderColsPopover();
}
function renderColsPopover() {
  colsPopover.replaceChildren();
  const head = document.createElement("div"); head.className = "hidden-head";
  const title = document.createElement("strong"); title.textContent = "Columns";
  const resetCols = document.createElement("button"); resetCols.type = "button"; resetCols.className = "quiet-button";
  resetCols.textContent = "Reset"; resetCols.disabled = !customHidden(state.hiddenCols) && state.colOrder.length === 0;
  resetCols.addEventListener("click", () => { state.hiddenCols = [...DEFAULT_HIDDEN]; state.colOrder = []; render(); renderColsPopover(); });
  head.append(title, resetCols);
  colsPopover.append(head);
  const wrap = document.createElement("div"); wrap.className = "col-filter-checks";
  const hidden = new Set(state.hiddenCols);
  const metrics = orderedMetrics();
  const visibleCount = ALL_METRIC_KEYS.length - hidden.size;
  let dragKey = null;
  const clearDropMarks = () => {
    for (const el of wrap.querySelectorAll(".col-order-item")) el.classList.remove("drop-before", "drop-after");
  };
  metrics.forEach(({ head: label, key }, idx) => {
    const row = document.createElement("div");
    row.className = "col-order-item";
    row.draggable = true;
    row.dataset.colKey = key;
    row.addEventListener("dragstart", (e) => {
      dragKey = key;
      row.classList.add("dragging");
      e.dataTransfer.effectAllowed = "move";
      e.dataTransfer.setData("text/plain", key);
    });
    row.addEventListener("dragend", () => {
      dragKey = null;
      row.classList.remove("dragging");
      clearDropMarks();
    });
    row.addEventListener("dragover", (e) => {
      if (!dragKey || dragKey === key) return;
      e.preventDefault();
      e.dataTransfer.dropEffect = "move";
      clearDropMarks();
      const rect = row.getBoundingClientRect();
      row.classList.add(e.clientY < rect.top + rect.height / 2 ? "drop-before" : "drop-after");
    });
    row.addEventListener("drop", (e) => {
      e.preventDefault();
      const fromKey = dragKey || e.dataTransfer.getData("text/plain");
      if (!fromKey || fromKey === key) return;
      const order = [...(state.colOrder.length ? state.colOrder : ALL_METRIC_KEYS)];
      const fromIdx = order.indexOf(fromKey);
      let targetIdx = order.indexOf(key);
      if (fromIdx < 0 || targetIdx < 0) return;
      const after = row.classList.contains("drop-after");
      order.splice(fromIdx, 1);
      targetIdx = order.indexOf(key) + (after ? 1 : 0);
      order.splice(targetIdx, 0, fromKey);
      state.colOrder = normalizeColOrder(order);
      clearDropMarks();
      render();
      renderColsPopover();
    });

    const handle = document.createElement("span");
    handle.className = "drag-handle"; handle.textContent = "⋮⋮"; handle.title = "Drag to reorder";
    handle.setAttribute("aria-hidden", "true");

    const labelEl = document.createElement("label"); labelEl.className = "col-order-label";
    const cb = document.createElement("input"); cb.type = "checkbox";
    const isVis = !hidden.has(key);
    cb.checked = isVis;
    cb.disabled = isVis && visibleCount <= 1;
    cb.addEventListener("change", () => {
      const next = new Set(state.hiddenCols);
      if (cb.checked) next.delete(key);
      else if (ALL_METRIC_KEYS.length - next.size > 1) next.add(key);
      state.hiddenCols = ALL_METRIC_KEYS.filter((k) => next.has(k));
      render();
      renderColsPopover();
    });
    const text = document.createElement("span"); text.textContent = label;
    labelEl.append(cb, text);

    const btns = document.createElement("span"); btns.className = "col-move-btns";
    const up = document.createElement("button"); up.type = "button"; up.className = "col-move-btn";
    up.textContent = "↑"; up.title = `Move ${label} up`; up.setAttribute("aria-label", `Move ${label} up`);
    up.disabled = idx === 0;
    up.addEventListener("click", (e) => { e.stopPropagation(); moveCol(key, idx - 1); });
    const down = document.createElement("button"); down.type = "button"; down.className = "col-move-btn";
    down.textContent = "↓"; down.title = `Move ${label} down`; down.setAttribute("aria-label", `Move ${label} down`);
    down.disabled = idx === metrics.length - 1;
    down.addEventListener("click", (e) => { e.stopPropagation(); moveCol(key, idx + 1); });
    btns.append(up, down);

    row.append(handle, labelEl, btns);
    wrap.append(row);
  });
  colsPopover.append(wrap);
}
colsTrigger.addEventListener("click", (e) => { e.stopPropagation(); setColsOpen(colsPopover.hidden); });
document.addEventListener("click", (e) => { if (!colsPopover.hidden && !e.target.closest("#cols-menu")) setColsOpen(false); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !colsPopover.hidden) setColsOpen(false, true); });

function renderHidden() {
  $("hidden-panel").hidden = hiddenModels.size === 0;
  $("hidden-title").textContent = `Hidden ${hiddenModels.size}`;
  // One entry per model: its name restores every effort, an effort badge restores just that one.
  const groups = new Map();
  for (const id of hiddenModels) {
    let name = id;
    try { name = JSON.parse(id)[1] ?? id; } catch { /* Show the raw id. */ }
    const { base, effort } = splitModelName(name);
    if (!groups.has(base)) groups.set(base, []);
    groups.get(base).push({ id, name, effort });
  }
  const restoreButton = (label, html, ids) => {
    const button = document.createElement("button"); button.type = "button";
    button.title = `Show ${label} again`; button.setAttribute("aria-label", button.title);
    button.innerHTML = html;
    button.addEventListener("click", () => unhideModels(ids));
    return button;
  };
  // Named makers in tab order, then the rest; models by name within a maker.
  const makers = Object.values(D.makers).map(([, creator]) => creator).filter(Boolean);
  const place = ([, items]) => {
    const creator = D.models[modelIdToIndex.get(items[0].id)]?.creator ?? "";
    return [makers.includes(creator) ? makers.indexOf(creator) : makers.length, creator];
  };
  const sorted = [...groups].sort((a, b) => {
    const [x, y] = [place(a), place(b)];
    return x[0] - y[0] || x[1].localeCompare(y[1]) || a[0].localeCompare(b[0]);
  });
  $("hidden-list").replaceChildren(...sorted.map(([base, items]) => {
    const group = document.createElement("span"); group.className = "hidden-group";
    const color = modelTone(D.models[modelIdToIndex.get(items[0].id)]).color;
    items.sort((a, b) => EFFORT_ORDER[a.effort] - EFFORT_ORDER[b.effort]);
    group.append(restoreButton(base, `<span style="color:${color}">${escapeHTML(base)}</span>`, items.map((item) => item.id)),
      ...items.filter((item) => item.effort).map((item) => restoreButton(item.name, effortBadgeHTML(item.effort), [item.id])));
    return group;
  }));
}
$("restore-hidden").addEventListener("click", clearHiddenModels);

presetsTrigger.addEventListener("click", (e) => { e.stopPropagation(); setPresetsOpen(presetsPopover.hidden); });
document.addEventListener("click", (e) => { if (!presetsPopover.hidden && !e.target.closest("#presets-menu")) setPresetsOpen(false); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !presetsPopover.hidden) setPresetsOpen(false, true); });

$("reset-filters").addEventListener("click", () => {
  activePresetName = null;
  let defaults = null;
  try { defaults = localStorage.getItem(DEFAULT_KEY); } catch { /* Built-in defaults remain available. */ }
  let favList = [];
  try {
    const saved = JSON.parse(defaults);
    if (Array.isArray(saved?.favorites)) favList = saved.favorites;
  } catch { /* Older or missing defaults restore an empty favorites list. */ }
  applySnapshot(defaults, favList);
  settingsFeedback("reset-filters", "Defaults restored · VS cleared");
});
let settingsNotice;
const feedbackTimers = new Map();
function settingsFeedback(buttonId, message, failed = false) {
  const button = buttonId ? $(buttonId) : null, status = $("settings-status");
  if (button) {
    clearTimeout(feedbackTimers.get(buttonId));
    button.classList.remove("feedback-success", "feedback-error");
    void button.offsetWidth;
    button.classList.add(failed ? "feedback-error" : "feedback-success");
    feedbackTimers.set(buttonId, setTimeout(() => {
      button.classList.remove("feedback-success", "feedback-error");
      feedbackTimers.delete(buttonId);
    }, 1300));
  }
  status.classList.toggle("feedback-error", failed);
  status.textContent = message;
  clearTimeout(settingsNotice);
  settingsNotice = setTimeout(() => { status.textContent = ""; }, 3000);
}

$("sub").innerHTML = `Collected ${D.fetched} · <a href="${D.sources.aa}" target="_blank" rel="noopener noreferrer">Artificial Analysis</a>` +
  (D.lbDate ? ` · <a href="${D.sources.lb}" target="_blank" rel="noopener noreferrer">LiveBench</a>` : " · LiveBench unavailable") +
  (D.has3d ? ` · <a href="${D.sources.threed}" target="_blank" rel="noopener noreferrer">DesignArena 3D</a>` : " · DesignArena 3D unavailable") +
  ` · <a href="https://github.com/savvy773/ai-analysis/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT License</a>` +
  D.warnings.map((w) => ` · <strong>${escapeHTML(w)}</strong>`).join("");
$("q").value = state.q;
if (![...$("top").options].some((o) => +o.value === state.top)) $("top").add(new Option(state.top === 0 ? "All" : String(state.top), state.top));
$("top").value = String(state.top);
renderTabs(); render();
// After a reload, bring the remembered row into the table's own scroll area (runs before the first paint).
{
  const row = document.querySelector("#body tr.sel"), box = document.querySelector(".leaderboard");
  if (row && row.offsetTop + row.offsetHeight > box.clientHeight) box.scrollTop = row.offsetTop - box.clientHeight / 2;
}
</script>
</body>
</html>
"""
