"""모든 모델 데이터를 담은 단일 HTML 리포트. 필터·정렬·검색은 브라우저에서 처리한다."""
import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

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
        "colors": st.MAKER_COLOR,
        "metrics": [{"head": h, "key": k, "high": d.SORTS[k][1], "help": st.METRIC_HELP[k]} for h, k in st.METRICS],
        "fetched": fetched_at.astimezone().strftime("%y%m%d %H:%M"),
        "lbDate": lb_date,
        "warnings": d.coverage_warnings(models),
        "sources": {
            "aa": d.URL,
            "lb": d.LB_URL,
            "arena": "https://lmarena.ai/leaderboard",
            "swe": "https://www.swebench.com/",
        },
    }
    data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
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
  --bg: #f4f6fb; --panel: #ffffff; --panel-2: #f8fafd; --text: #111827; --muted: #64748b;
  --line: rgba(15, 23, 42, .09); --line-strong: rgba(15, 23, 42, .16);
  --accent: #4f6bed; --accent-soft: rgba(79, 107, 237, .12);
  --best: #15803d; --best-bg: #dcfce7; --good: #2f855a; --poor: #94a3b8;
  --row-hover: #f1f5ff; --chip: #eef2fa;
  --shadow: 0 1px 2px rgba(15, 23, 42, .04), 0 4px 14px rgba(15, 23, 42, .04);
  --favorite-bg: #fff9e6; --favorite-hover: #fff1c7; --favorite-accent: #c58214;
  --maker-Anthropic: #c84b17; --maker-OpenAI: #0b875b; --maker-Google: #1d56d8; --maker-fade: #9aa7bd;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0f1117; --panel: #161923; --panel-2: #1c2030; --text: #e2e8f0; --muted: #8b95b0;
    --line: rgba(148, 163, 184, .13); --line-strong: rgba(148, 163, 184, .24);
    --accent: #7aa2f7; --accent-soft: rgba(122, 162, 247, .16);
    --best: #9ece6a; --best-bg: rgba(158, 206, 106, .16); --good: #b5e8b0; --poor: #64748b;
    --row-hover: #1e2436; --chip: #1e2233;
    --shadow: 0 1px 2px rgba(0, 0, 0, .25), 0 8px 24px rgba(0, 0, 0, .22);
    --favorite-bg: rgba(229, 184, 90, .11); --favorite-hover: rgba(229, 184, 90, .18); --favorite-accent: #e5b85a;
    --maker-Anthropic: #ff9463; --maker-OpenAI: #3ee39f; --maker-Google: #6ea8ff; --maker-fade: #4c566e;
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
main { max-width: 930px; margin: 0 auto; padding: 14px 20px 20px; }
h1 { font-size: 14px; font-weight: 700; letter-spacing: -.015em; line-height: 1.2; margin: 0; white-space: nowrap; }
.report-header { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; margin-bottom: 8px; }
.links-menu { position: relative; }
.links-trigger { height: 26px; padding: 0 9px; font-size: 12px; border-radius: 7px; display: inline-flex; align-items: center; gap: 4px; }
.links-popover { position: absolute; top: calc(100% + 6px); left: 0; z-index: 20; min-width: 215px; padding: 5px;
  background: var(--panel); border: 1px solid var(--line-strong); border-radius: 10px; box-shadow: var(--shadow); }
.links-popover::before { content: ""; position: absolute; left: 0; right: 0; top: -8px; height: 8px; }
.links-popover[hidden] { display: none; }
.bench-link { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 7px 9px; border-radius: 7px;
  text-decoration: none; color: var(--text); font-size: 12px; font-weight: 500; transition: background .12s ease, color .12s ease; }
.bench-link small { color: var(--muted); font-size: 10.5px; font-weight: 400; display: block; margin-top: 1px; }
.bench-link .ext { color: var(--muted); font-size: 11px; flex-shrink: 0; }
.bench-link:hover { background: var(--row-hover); color: var(--accent); }
.bench-link:hover .ext { color: var(--accent); }
.header-actions { display: flex; align-items: center; gap: 6px; margin-left: auto; font-size: 12px; }
.header-actions #q { flex: 0 1 150px; width: 150px; max-width: 150px; min-width: 110px; }
.header-actions #q, .header-actions .quiet-button { height: 26px; padding: 1px 9px; border-radius: 7px; }
.report-footer { margin-top: 10px; padding-top: 8px; border-top: 1px solid var(--line); }
.report-footer .sub { margin: 0; text-align: center; font-size: 11px; line-height: 1.3; }
.sub { color: var(--muted); font-size: 11.5px; margin: 0 0 6px; }
.toolbar-top { display: flex; flex-wrap: wrap; gap: 4px; align-items: center; margin-bottom: 8px; font-size: 12px;
  padding: 5px 7px; background: var(--panel); border: 1px solid var(--line); border-radius: 10px; box-shadow: var(--shadow); }
.report-header .tabs { font-size: 12px; padding: 2px; gap: 2px; border-radius: 8px; }
.report-header .tabs button { padding: 3px 8px; border-radius: 6px; }
.report-header .tabs .dot { width: 6px; height: 6px; margin-right: 4px; }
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
.toolbar-top .sort-settings { margin-left: 2px; padding-left: 6px; border-left: 1px solid var(--line); min-width: 0; flex-wrap: nowrap; height: 26px; }
.controls { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 8px; }
.tabs { display: flex; gap: 2px; background: var(--chip); padding: 3px; border-radius: 9px; border: 1px solid var(--line); flex-wrap: wrap; }
.tabs button { border: 0; background: transparent; color: var(--muted); padding: 5px 9px;
  border-radius: 7px; font: inherit; font-weight: 600; cursor: pointer; }
.tabs button:hover:not(.on) { color: var(--text); }
.tabs button.on { background: var(--panel); color: var(--text); font-weight: 600;
  box-shadow: 0 1px 3px rgba(0,0,0,.16); }
.tabs .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
input, select { font: inherit; color: var(--text); background: var(--panel); border: 1px solid var(--line);
  border-radius: 8px; padding: 6px 10px; }
input:hover, select:hover { border-color: var(--line-strong); }
input:focus, select:focus { border-color: var(--accent); outline: none; box-shadow: 0 0 0 3px var(--accent-soft); }
input { flex: 1; min-width: 160px; }
#q { flex: 0 1 180px; width: 180px; min-width: 140px; }
.filter-controls { display: flex; flex-wrap: wrap; align-items: center; gap: 4px; }
.score-filter { display: inline-flex; align-items: center; gap: 2px; height: 26px; padding: 0 1px 0 6px;
  background: var(--panel-2); border: 1px solid var(--line); border-radius: 7px; transition: border-color .12s ease; }
.score-filter:hover { border-color: var(--line-strong); }
.score-filter:focus-within { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent-soft); }
.score-filter > label { color: var(--muted); font-size: 11px; font-weight: 500; line-height: 1; white-space: nowrap; cursor: pointer; }
.toolbar-top .score-filter select { width: auto; min-width: 0; height: 24px; padding: 0 2px 0 2px; border: 0;
  background: transparent; font-size: 11px; font-weight: 600; border-radius: 5px; cursor: pointer; }
.toolbar-top .score-filter select:focus { box-shadow: none; }
.toolbar-top .score-filter select option { background: var(--panel); color: var(--text); }
.toolbar-top #reset-scores { width: 26px; height: 26px; padding: 0; border-radius: 7px; font-size: 14px; line-height: 1; }
.quiet-button { border: 1px solid var(--line); border-radius: 8px; padding: 5px 10px;
  font: inherit; font-weight: 500; color: var(--text); background: var(--panel); cursor: pointer; }
.quiet-button:hover:not(:disabled) { background: var(--row-hover); border-color: var(--accent); color: var(--accent); }
.quiet-button:disabled { opacity: .4; cursor: default; }
.reset-button { color: #986000; background: #fff3dc; border-color: #d8ae68; }
.reset-button:hover:not(:disabled) { background: #ffe9bf; border-color: #b17a26; color: #7c4d00; }
.settings-toast { position: fixed; bottom: 18px; right: 18px; z-index: 5; padding: 10px 14px;
  border: 1px solid var(--line-strong); border-radius: 10px; color: var(--text); background: var(--panel); box-shadow: var(--shadow); }
.settings-toast:empty { display: none; }
.quiet-button.feedback-success { color: var(--best); background: var(--best-bg);
  border-color: var(--best); box-shadow: 0 0 0 3px color-mix(in srgb, var(--best) 18%, transparent);
  animation: settings-feedback .22s ease-out; }
.quiet-button.feedback-error, .settings-toast.feedback-error { border-color: #e57373; color: #c44343; }
@keyframes settings-feedback { from { transform: scale(.94); } to { transform: scale(1); } }
@media (prefers-reduced-motion: reduce) { .quiet-button.feedback-success { animation: none; } * { transition: none !important; } }
@media (prefers-color-scheme: dark) {
  .reset-button { color: #efc17b; background: rgba(239, 193, 123, .12); border-color: rgba(239, 193, 123, .28); }
  .reset-button:hover:not(:disabled) { background: rgba(239, 193, 123, .2); border-color: rgba(239, 193, 123, .5); color: #f6d59d; }
}
.sort-settings { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; }
.toggle { display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; cursor: pointer; }
.toggle input { appearance: none; flex: none; min-width: 0; width: 28px; height: 17px; margin: 0;
  padding: 2px; border-radius: 12px; background: var(--line); cursor: pointer; }
.toggle input::before { content: ""; display: block; width: 11px; height: 11px; border-radius: 50%;
  background: var(--muted); transition: transform .15s; }
.toggle input:checked { background: var(--accent); }
.toggle input:checked::before { transform: translateX(10px); background: var(--panel); }
#sort-order { color: var(--accent); flex: 0 1 auto; max-width: 240px; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.compare-heading { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.result-summary { display: flex; align-items: center; justify-content: flex-end; gap: 6px; min-width: 0; flex: 1 1 auto; height: 26px; color: var(--muted); font-size: 11px; white-space: nowrap; overflow: hidden; }
#result-count { flex: 0 1 auto; overflow: hidden; text-overflow: ellipsis; }
.compare-shortcuts { display: flex; align-items: center; gap: 4px; flex-shrink: 0; height: 26px; }
.clear-separator { color: var(--muted); }
.compare-shortcuts .quiet-button { padding: 2px 6px; font-size: 11px; }
#jump-compare { width: auto; min-width: 60px; color: var(--accent); font-variant-numeric: tabular-nums; }
.comparison .sub { margin: 4px 0 8px; }
.compare-check, .favorite-check { min-width: 0; width: 16px; height: 16px; margin: 0; vertical-align: middle; cursor: pointer; }
.favorite-check { accent-color: #c99223; }
.leaderboard th.favorite-heading { text-transform: none; }
.compare-check:disabled { opacity: .3; cursor: default; }
.leaderboard { max-height: clamp(700px, calc(100vh - 190px), 1040px); overflow: auto; overflow-anchor: none; }
.leaderboard table { table-layout: fixed; min-width: 720px; }
.leaderboard th { height: 30px; padding: 4px 10px; line-height: 18px; }
.leaderboard td { height: 26px; padding: 3px 10px; line-height: 18px; }
.leaderboard thead th { z-index: 1; }
.leaderboard th:first-child { width: 36px; }
.leaderboard th[data-k="cost"] { width: 80px; }
.leaderboard th[data-k="time"] { width: 88px; }
.leaderboard th[data-k="score"] { width: 82px; }
.leaderboard th[data-k="tb"], .leaderboard th[data-k="agentic"] { width: 88px; }
.leaderboard th:nth-last-child(2) { width: 38px; }
.leaderboard th:last-child { width: 42px; }
.leaderboard th:nth-last-child(-n+2), .leaderboard td:nth-last-child(-n+2) { text-align: center; padding-left: 4px; padding-right: 4px; }
.leaderboard td.model { overflow: hidden; text-overflow: ellipsis; }
.sort-indicator { display: inline-block; margin-left: 3px; font-size: 10px; }
.sort-indicator:empty { display: none; }
.sort-button { border: 0; padding: 0; background: none; color: inherit; font: inherit; cursor: pointer; }
#q[aria-invalid="true"] { border-color: #e57373; }
.rank-middle-good { color: #245b9c; background: #eaf2ff; }
.rank-middle-poor { color: #80651d; background: #fff9e8; }
.rank-last { color: #a14e12; background: #fff0df; }
@media (prefers-color-scheme: dark) {
  .rank-middle-good { color: #a6c8ff; background: #253955; }
  .rank-middle-poor { color: #dcc787; background: #383322; }
  .rank-last { color: #efb176; background: #3e3025; }
}
.winner { color: var(--best); background: var(--best-bg); font-weight: 600; }
.badge { display: inline-block; font-size: 10px; margin-left: 6px; padding: 1px 5px;
  border: 1px solid currentColor; border-radius: 4px; }
#vs-result th { text-transform: none; letter-spacing: 0; white-space: normal; min-width: 120px; cursor: default; }
#vs-result tbody tr { cursor: default; }
#vs-result { overflow: auto; overflow-anchor: none; }
#vs-result.is-empty { border-style: dashed; background: transparent; box-shadow: none; }
#vs-result.is-empty .empty { padding: 10px 14px; font-size: 12px; display: flex; align-items: center; justify-content: center; }
#vs-result table { table-layout: fixed; min-width: 600px; }
#vs-result th { height: 42px; overflow: hidden; text-overflow: ellipsis; }
#vs-result th:first-child { width: 90px; }
#vs-result td:not(:first-child), #vs-result th:not(:first-child) { text-align: right; }
@media (max-width: 600px) {
  main { padding: 12px 10px 20px; }
  .tabs { width: 100%; }
  .tabs button { flex: 1; padding: 6px 8px; }
  .header-actions { width: 100%; }
  .header-actions #q { flex: 1; width: auto; }
  .toolbar-top .sort-settings { margin-left: 0; padding-left: 0; border-left: 0; }
  th, td { padding: 6px 8px; }
}
.comparison { margin-top: 10px; }
.comparison-meta { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; min-width: 0; }
.comparison-meta .sub { margin: 0; }
.recommendations { margin-top: 10px; }
.recommendations h2 { font-size: 13.5px; margin: 0; }
.recommendation-heading { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 6px; }
.recommendation-meta { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; min-width: 0; }
.recommendation-meta .sub { margin: 0; }
.weight-control { display: inline-flex; align-items: center; gap: 10px; }
.weight-control input[type="range"] { -webkit-appearance: none; appearance: none; flex: none; width: 124px; min-width: 0;
  height: 4px; padding: 0; border: 0; border-radius: 999px; cursor: pointer; outline: none;
  background: linear-gradient(to right, var(--accent) 0%, var(--accent) var(--pct, 60%), var(--line-strong) var(--pct, 60%), var(--line-strong) 100%); }
.weight-control input[type="range"]:focus { box-shadow: none; }
.weight-control input[type="range"]:focus-visible::-webkit-slider-thumb { box-shadow: 0 0 0 4px var(--accent-soft); }
.weight-control input[type="range"]::-webkit-slider-thumb { -webkit-appearance: none; appearance: none;
  width: 13px; height: 13px; border-radius: 50%; background: var(--panel); border: 2px solid var(--accent);
  box-shadow: 0 1px 4px rgba(0,0,0,.32); transition: transform .12s ease, box-shadow .12s ease, background .12s ease; }
.weight-control input[type="range"]:hover::-webkit-slider-thumb { transform: scale(1.14); background: var(--accent); }
.weight-control input[type="range"]::-moz-range-track { height: 4px; border: 0; border-radius: 999px; background: var(--line-strong); }
.weight-control input[type="range"]::-moz-range-progress { height: 4px; border-radius: 999px; background: var(--accent); }
.weight-control input[type="range"]::-moz-range-thumb { width: 13px; height: 13px; border-radius: 50%;
  background: var(--panel); border: 2px solid var(--accent); box-shadow: 0 1px 4px rgba(0,0,0,.32); }
#weight-label { min-width: 124px; font-size: 11.5px; color: var(--muted); font-variant-numeric: tabular-nums; }
#recommendations-result { overflow: auto; }
#recommendations-result table { table-layout: fixed; min-width: 520px; }
#recommendations-result th:first-child { width: 34px; }
#recommendations-result th:nth-child(n+3) { width: 84px; }
#recommendations-result td, #recommendations-result th { height: 26px; padding: 3px 10px; }
#recommendations-result td.model { overflow: hidden; text-overflow: ellipsis; }
#recommendations-result th, #recommendations-result tr { cursor: default; }
.comparison h2 { font-size: 13.5px; margin: 0; }
.compare-heading { margin-bottom: 6px; }
.comparison select { min-width: 0; max-width: 100%; }
.comparison label { display: flex; align-items: center; gap: 8px; }
.comparison th:first-child, .comparison td:first-child { text-align: left; }
.card { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; overflow-x: auto; box-shadow: var(--shadow); }
table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
th, td { padding: 6px 10px; text-align: right; white-space: nowrap; }
#vs-result th + th, #vs-result td + td { border-left: 1px solid var(--line); }
th:nth-child(2), td:nth-child(2) { text-align: left; }
thead th { position: sticky; top: 0; background: var(--panel-2); border-bottom: 1px solid var(--line-strong);
  font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); cursor: pointer;
  user-select: none; }
thead th:hover { color: var(--text); }
thead th.sorted { color: var(--accent); }
tbody tr { border-top: 1px solid var(--line); cursor: pointer; transition: background .1s ease; }
tbody tr:hover { background: var(--row-hover); }
tbody tr.sel { background: var(--row-hover); }
.leaderboard tbody tr.sel td:first-child { box-shadow: inset 3px 0 var(--accent); }
.leaderboard tr.favorite { background: var(--favorite-bg); }
.leaderboard tr.favorite:hover, .leaderboard tr.favorite.sel { background: var(--favorite-hover); }
.leaderboard tr.favorite td:first-child { box-shadow: inset 3px 0 var(--favorite-accent); }
.leaderboard tr.favorite td.model { font-weight: 700; }
td.rank { color: var(--muted); width: 36px; font-size: 12px; }
td.model { font-weight: 500; }
td.model.tier-top { font-weight: 600; }
td.model.tier-low { font-weight: 400; }
td.cost { font-weight: 600; }
td.best { color: var(--best); font-weight: 700; }
td.best span { padding: 0; }
td.good { color: var(--good); }
td.poor, td.none { color: var(--poor); }
.legend { display: flex; flex-wrap: wrap; gap: 10px; color: var(--muted); font-size: 11px; margin-top: 7px; padding: 0 2px; }
.legend b.best { color: var(--best); } .legend b.good { color: var(--good); } .legend b.poor { color: var(--poor); }
.shared-mark { color: var(--muted); font-size: 11px; margin-left: 1px; }
.detail { margin-top: 8px; background: var(--panel); border: 1px solid var(--line); border-radius: 10px; box-shadow: var(--shadow);
  padding: 8px 12px; display: flex; flex-direction: column; gap: 7px; }
.detail .name { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; font-size: 13px; font-weight: 600; }
.detail .detail-meta { color: var(--muted); font-weight: 400; font-size: 11.5px; }
.detail .detail-pill { font-size: 10.5px; font-weight: 500; color: var(--muted); background: var(--chip); padding: 1px 6px; border-radius: 999px; }
.detail .detail-link { margin-left: auto; font-size: 11px; font-weight: 500; text-decoration: none; color: var(--accent);
  padding: 2px 8px; border-radius: 999px; background: var(--accent-soft); }
.detail .detail-link:hover { text-decoration: underline; }
.detail-kpis { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.detail .kpi { background: var(--panel-2); border: 1px solid var(--line); border-radius: 7px; padding: 4px 9px; min-width: 0;
  display: inline-flex; align-items: baseline; gap: 7px; }
.detail .k, .detail .v { white-space: nowrap; }
.detail .k { color: var(--muted); font-size: 10.5px; } .detail .v { font-size: 12px; font-weight: 600; font-variant-numeric: tabular-nums; }
.empty { padding: 24px; text-align: center; color: var(--muted); }
a { color: var(--accent); }
</style>
</head>
<body>
<main>
  <header class="report-header">
    <h1>AI Comparison</h1>
    <div class="maker-controls">
      <div class="tabs" id="tabs"></div>
      <label class="toggle maker-toggle" title="Toggle multi-provider mode: click providers to exclude or include them."><input id="maker-multi" type="checkbox" role="switch"><span>Multi</span></label>
    </div>
    <div class="header-actions">
    <div class="links-menu" id="links-menu">
      <button class="quiet-button links-trigger" id="links-trigger" type="button" aria-haspopup="true" aria-expanded="false" title="Open benchmark sites in a new tab.">Links ▾</button>
      <div class="links-popover" id="links-popover" role="menu" hidden></div>
    </div>
    <input id="q" type="search" aria-label="Search models" placeholder="Search models" title="Search model or maker; regex allowed.">
    <button class="quiet-button" id="save-defaults" type="button" aria-label="Save current settings and favorites as defaults" title="Save settings and favorites.">Save</button>
    <button class="quiet-button reset-button" id="reset-filters" type="button" aria-label="Restore defaults" title="Restore saved defaults; clear VS.">Reset</button>
    </div>
  </header>
  <div class="toolbar-top">
    <div class="filter-controls">
    <div class="score-filter">
      <label for="top" title="Top models by Intelligence.">Top</label>
      <select id="top" aria-label="Top models by Intelligence" title="Top models by Intelligence.">
        <option value="20" selected>20</option><option value="30">30</option>
        <option value="40">40</option><option value="50">50</option>
      </select>
    </div>
    <div class="score-filter">
      <label for="released" title="Latest = each brand's two newest versions; months = released within that time.">Rel</label>
      <select id="released" title="Latest = each brand's two newest versions; months = released within that time.">
        <option value="latest">Latest</option><option value="6">6 mo</option>
        <option value="12">12 mo</option><option value="all">All</option>
      </select>
    </div>
    <div class="score-filter">
      <label for="min-score" title="Minimum Intelligence; Any = no limit.">Intelli</label>
      <select id="min-score" title="Minimum Intelligence; Any = no limit."></select>
    </div>
    <div class="score-filter">
      <label for="min-terminal" title="Minimum Terminal (%); Any = no limit.">Term</label>
      <select id="min-terminal" title="Minimum Terminal (%); Any = no limit."></select>
    </div>
    <div class="score-filter">
      <label for="min-agentic" title="Minimum Agentic; Any = no limit.">Agent</label>
      <select id="min-agentic" title="Minimum Agentic; Any = no limit."></select>
    </div>
    <button class="quiet-button reset-button" id="reset-scores" type="button" aria-label="Reset minimum scores to Any" title="Set all minimum scores to Any.">↺</button>
    </div>
    <div class="sort-settings">
      <label class="toggle" title="Sort by multiple columns; ties use displayed values."><input id="multi-sort" type="checkbox" role="switch">Multi</label>
    </div>
    <div class="result-summary"><span id="result-count" role="status"></span><span id="sort-order"></span></div>
    <div class="compare-shortcuts"><button class="quiet-button" id="jump-compare" type="button" title="Jump to comparison.">VS 0/4 ↓</button>
      <button class="quiet-button" id="clear-favorites" type="button" title="Clear favorites.">Clear fav</button>
      <span class="clear-separator" aria-hidden="true">|</span>
      <button class="quiet-button" id="clear-compare-top" type="button" title="Clear VS selections.">Clear</button></div></div>
  <div class="card leaderboard" tabindex="0" role="region" aria-label="Model leaderboard"><table><thead><tr id="head"></tr></thead><tbody id="body"></tbody></table></div>
  <div class="legend">
    <span><b class="best">Best in view</b></span><span><b class="good">●</b> Top 30%</span>
    <span><b class="poor">●</b> Bottom 30%</span><span>* Model-level LiveBench (shared across efforts)</span><span>Click headers to sort · Check up to 4 models to compare</span>
  </div>
  <div class="detail" id="detail"></div>
  <section class="comparison" aria-labelledby="vs-title" tabindex="-1">
    <div class="compare-heading">
      <div class="comparison-meta">
        <h2 id="vs-title">Compare <span id="compare-count">0 / 4</span></h2>
        <p class="sub">Green: first · Blue / yellow: middle · Amber: last</p>
      </div>
      <button id="clear-compare" class="quiet-button" type="button">Clear</button>
    </div>
    <div class="card" id="vs-result" aria-live="polite"></div>
  </section>
  <section class="recommendations" aria-labelledby="recommendations-title">
    <div class="recommendation-heading">
      <div class="recommendation-meta">
        <h2 id="recommendations-title">Recommended</h2>
        <p class="sub" id="recommendation-summary"></p>
      </div>
      <label class="weight-control" for="cost-weight"><span id="weight-label"></span>
        <input id="cost-weight" type="range" min="0" max="100" step="10" value="60" aria-label="Cost weight as a percentage">
      </label>
    </div>
    <div class="card" id="recommendations-result" aria-live="polite"></div>
  </section>
  <footer class="report-footer"><div class="sub" id="sub"></div></footer>
</main>
<div id="settings-status" class="settings-toast" role="status"></div>
<script>
const D = /*DATA*/null;
const state = { maker: "all", makers: [], makerMulti: false, top: 20, q: "", min: 40, terminalMin: 0, agenticMin: 0, released: "latest", sort: "cost", desc: false, sel: null, ...D.view, compare: [], multi: false, sortKeys: [], costWeight: 60 };
const MAKER_KEYS = Object.keys(D.makers).filter((k) => k !== "all");
state.makers = state.maker && state.maker !== "all" && Object.hasOwn(D.makers, state.maker) ? [state.maker] : [];
const $ = (id) => document.getElementById(id);
const metric = (k) => D.metrics.find((m) => m.key === k);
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
        map.set(`${creator}|${fam}`, { pct: 40, cls: "tier-low" });
        return;
      }
      const ratio = activeCount <= 1 ? 1 : 1 - i / (activeCount - 1);
      const pct = Math.round(44 + ratio * 56);
      const cls = ratio >= 0.85 ? "tier-top" : ratio <= 0.35 ? "tier-low" : "";
      map.set(`${creator}|${fam}`, { pct, cls });
    });
  }
  return map;
})();
function makerVar(creator) {
  return D.colors[creator] ? `var(--maker-${creator}, ${D.colors[creator]})` : "";
}
function modelTone(m) {
  const base = makerVar(m?.creator);
  if (!base) return { color: "inherit", cls: "" };
  const tier = makerTierMap.get(`${m.creator}|${familyId(m)}`) || { pct: 100, cls: "" };
  const color = tier.pct >= 100 ? base : `color-mix(in srgb, ${base} ${tier.pct}%, var(--maker-fade))`;
  return { color, cls: tier.cls };
}
const STORAGE_KEY = "ai-analysis.ui.v1";
const DEFAULT_KEY = "ai-analysis.defaults.v1";
const FAVORITES_KEY = "ai-analysis.favorites.v1";
const modelId = (model) => JSON.stringify([model.creator, model.name]);
const favorites = new Set();
try {
  const saved = JSON.parse(localStorage.getItem(FAVORITES_KEY));
  if (Array.isArray(saved)) for (const id of saved) if (typeof id === "string") favorites.add(id);
} catch { /* Favorites still work when storage is unavailable or invalid. */ }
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
  $("clear-favorites").disabled = favorites.size === 0;
}
function toggleFavorite(index, checked) {
  const model = D.models[index];
  if (!model) return;
  const id = modelId(model);
  if (checked) favorites.add(id); else favorites.delete(id);
  saveFavorites();
}
const MINIMUMS = [
  { id: "min-score", key: "min", value: (m) => m.score, options: [0, 40, 45, 50, 55, 60] },
  { id: "min-terminal", key: "terminalMin", value: (m) => m.tb == null ? null : m.tb * 100, options: [0, 40, 45, 50, 55, 60] },
  { id: "min-agentic", key: "agenticMin", value: (m) => m.agentic, options: [0, 70, 75, 80] },
].map((f) => ({ ...f, available: D.models.some((m) => f.value(m) != null) }));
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
      if (metric(saved.sort)) state.sort = saved.sort;
      state.desc = saved.desc === true; state.multi = saved.multi === true;
      if (Array.isArray(saved.sortKeys)) {
        state.sortKeys = saved.sortKeys.filter((s, i, all) => s && metric(s.key) && all.findIndex((x) => x?.key === s.key) === i)
          .map((s) => ({ key: s.key, desc: s.desc === true }));
      }
      if (Array.isArray(saved.compare)) {
        state.compare = [...new Set(saved.compare.map((id) => D.models.findIndex((m) => JSON.stringify([m.creator, m.name]) === id)))]
          .filter((i) => i >= 0).slice(0, 4);
      }
    }
  } catch { /* Storage may be unavailable or contain invalid JSON. */ }
  const explicit = useExplicit ? D.view.explicit || [] : [];
  for (const key of explicit) if (["maker", "sort", "top", "q", "min", "terminalMin", "agenticMin", "released"].includes(key)) state[key] = D.view[key];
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
      min: state.min, terminalMin: state.terminalMin, agenticMin: state.agenticMin, released: state.released, sort: state.sort, desc: state.desc,
      multi: state.multi, sortKeys: state.sortKeys, costWeight: state.costWeight,
      compare: state.compare.map((i) => JSON.stringify([D.models[i].creator, D.models[i].name])) };
}
let lastSettingsJSON;
function saveSettings() {
  try {
    const serialized = JSON.stringify(settingsSnapshot());
    if (serialized === lastSettingsJSON) return;
    localStorage.setItem(STORAGE_KEY, serialized);
    lastSettingsJSON = serialized;
  } catch { /* Keep the controls working without persistent storage. */ }
}
restoreSettings();
function activeSorts() { return state.multi ? state.sortKeys : [{ key: state.sort, desc: state.desc }]; }
const fmt = {
  cost: (v) => "$" + v.toFixed(1), time: (v) => v.toFixed(1) + "s", score: (v) => v.toFixed(1),
  tb: (v) => (v * 100).toFixed(1) + "%", agentic: (v) => v.toFixed(1),
};

function matchesMaker(m) {
  if (!state.makers.length) return true;
  return state.makers.some((k) => k === "other" ? !D.named.includes(m.creator) : m.creator === D.makers[k][1]);
}

function matchesRelease(m) {
  if (state.released === "all") return true;
  if (state.released === "latest") return !m.old;
  return !m.released || m.released >= new Date(Date.now() - state.released * 30 * 864e5).toISOString().slice(0, 10);
}

function matchingModels(hidden = { older: [], unscored: [] }) {
  let rx = null;
  $("q").setAttribute("aria-invalid", "false");
  try { rx = state.q ? new RegExp(state.q, "i") : null; } catch { $("q").setAttribute("aria-invalid", "true"); return []; }
  // A source outage leaves a whole metric empty; skip its minimum instead of hiding every model.
  const active = MINIMUMS.filter((f) => f.available && state[f.key] > 0);
  const list = D.models.filter((m) => matchesMaker(m) && (!rx || rx.test(m.name + " " + m.creator)) &&
    active.every((f) => f.value(m) == null || f.value(m) >= state[f.key]));
  const scored = (m) => active.every((f) => f.value(m) != null);
  hidden.older = list.filter((m) => !matchesRelease(m));
  hidden.unscored = list.filter((m) => matchesRelease(m) && !scored(m));
  return list.filter((m) => matchesRelease(m) && scored(m));
}
function rows(list = matchingModels()) {
  list.sort((a, b) => b.score - a.score);
  if (state.top) list = list.slice(0, state.top);
  return list.sort((a, b) => {
    for (const { key, desc } of activeSorts()) {
      const sortValue = (value) => value == null || !state.multi ? value : Number((key === "tb" ? value * 100 : value).toFixed(1));
      const av = sortValue(a[key]), bv = sortValue(b[key]);
      if (av == null && bv == null) continue;
      if (av == null) return 1;
      if (bv == null) return -1;
      const delta = (av - bv) * (metric(key).high ? -1 : 1) * (desc ? -1 : 1);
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

function cls(key, v, t) {
  if (v == null) return "none";
  const x = t[key]; if (!x) return "";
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
    const dot = creator && D.colors[creator] ? `<span class="dot" style="background:${makerVar(creator)}"></span>` : "";
    const allActive = state.makers.length === 0;
    const on = k === "all" ? allActive : (state.makerMulti ? (allActive || state.makers.includes(k)) : state.makers.includes(k));
    return `<button type="button" data-k="${k}" class="${on ? "on" : ""}" aria-pressed="${on}">${dot}${label}</button>`;
  }).join("");
  $("maker-multi").checked = state.makerMulti;
}

function render() {
  const leaderboard = document.querySelector(".leaderboard"), comparison = $("vs-result");
  const scroll = { x: window.scrollX, y: window.scrollY, tableX: leaderboard.scrollLeft, tableY: leaderboard.scrollTop,
    compareX: comparison.scrollLeft, compareY: comparison.scrollTop };
  const focused = document.activeElement;
  const focusHeader = focused?.closest("#head th[data-k]")?.dataset.k;
  const hidden = { older: [], unscored: [] }, candidates = matchingModels(hidden);
  const list = rows([...candidates]), t = tiers(list);
  const sorts = activeSorts();
  $("sort-order").textContent = sorts.map(({ key, desc }) => `${metric(key).head} ${metric(key).high !== desc ? "↓" : "↑"}`).join(" › ");
  $("sort-order").title = $("sort-order").textContent;
  $("multi-sort").checked = state.multi; $("released").value = state.released;
  const reasons = Object.entries(hidden).filter(([, v]) => v.length);
  $("result-count").textContent = $("q").getAttribute("aria-invalid") === "true" ? "Invalid search" : `${list.length}/${D.models.length}` + (reasons.length ? ` (-${reasons.reduce((sum, [, v]) => sum + v.length, 0)})` : "");
  $("result-count").title = `${list.length} / ${D.models.length} models` + (reasons.length ? "\n\n" + reasons.map(([k, v]) => `${k}:\n${v.map((m) => m.name).join("\n")}`).join("\n\n") : "");
  const shortHead = { score: "Intelli" };
  $("head").innerHTML = `<th>#</th><th>Model</th>` + D.metrics.map(({ head, key, high }) => {
    const priority = sorts.findIndex((s) => s.key === key), active = priority >= 0, descending = active && high !== sorts[priority].desc;
    const label = shortHead[key] || head;
    return `<th data-k="${key}" class="${active ? "sorted" : ""}" aria-sort="${active ? (descending ? "descending" : "ascending") : "none"}"><button class="sort-button" title="${escapeHTML(head + " — " + metric(key).help)}">${label}<span class="sort-indicator">${active ? (descending ? "↓" : "↑") + (state.multi ? ` ${priority + 1}` : "") : ""}</span></button></th>`;
  }).join("") + `<th class="favorite-heading" title="Mark favorites.">Fav</th><th>VS</th>`;
  $("body").innerHTML = list.length ? list.map((m, i) => {
    const tone = modelTone(m);
    const cells = D.metrics.map(({ key }) => {
      const v = m[key], c = cls(key, v, t);
      const txt = v == null ? "–" : fmt[key](v);
      const shared = key === "agentic" && v != null && m.lb_shared;
      const mark = shared ? `<span class="shared-mark" aria-hidden="true">*</span>` : "";
      const tip = shared ? ` title="Model-level LiveBench score (shared across effort levels)"` : "";
      return `<td class="${key} ${c}"${tip}>${txt}${mark}</td>`;
    }).join("");
    const index = modelIndexes.get(m), checked = state.compare.includes(index), favorited = favorites.has(modelId(m));
    return `<tr data-i="${index}" tabindex="0" class="${state.sel === index ? "sel" : ""} ${favorited ? "favorite" : ""}">` +
      `<td class="rank">${i + 1}</td><td class="model ${tone.cls}" style="color:${tone.color}" title="${escapeHTML(m.name)}">${escapeHTML(m.name)}</td>${cells}` +
      `<td><input class="favorite-check" type="checkbox" data-favorite="${index}" aria-label="Favorite ${escapeHTML(m.name)}" ${favorited ? "checked" : ""}></td>` +
      `<td><input class="compare-check" type="checkbox" data-compare="${index}" aria-label="Compare ${escapeHTML(m.name)}" ${checked ? "checked" : ""} ${!checked && state.compare.length === 4 ? "disabled" : ""}></td></tr>`;
  }).join("") : `<tr><td colspan="9" class="empty">No matching models. Lower the minimums or reset filters.</td></tr>`;
  const selected = state.sel != null ? D.models[state.sel] : null;
  renderDetail(list.includes(selected) ? selected : list[0]);
  renderComparison();
  renderRecommendations(candidates);
  saveSettings();
  leaderboard.scrollLeft = scroll.tableX; leaderboard.scrollTop = scroll.tableY;
  comparison.scrollLeft = scroll.compareX; comparison.scrollTop = scroll.compareY;
  if (focusHeader) document.querySelector(`#head th[data-k="${focusHeader}"] button`)?.focus({ preventScroll: true });
  window.scrollTo({ left: scroll.x, top: scroll.y, behavior: "instant" });
}

const HTML_ESCAPE = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => HTML_ESCAPE[character]);
}
function selectModel(index) {
  const model = D.models[index];
  if (!model) return;
  state.sel = index;
  for (const row of document.querySelectorAll("#body tr[data-i]")) {
    row.classList.toggle("sel", +row.dataset.i === index);
  }
  renderDetail(model);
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
    ["In/1M", f(m.price_in, (v) => "$" + v.toFixed(1))], ["Out/1M", f(m.price_out, (v) => "$" + v.toFixed(1))],
    ["Speed", f(m.tps, (v) => v.toFixed(1) + " t/s")], ["TTFT", f(m.ttft, (v) => v.toFixed(1) + "s")],
    ["Context", f(m.context, (v) => (v / 1000).toLocaleString() + "K")],
    ["LB Coding", f(m.lb_coding, (v) => v.toFixed(1) + (m.lb_shared ? "*" : ""))],
  ];
  const modelUrl = m.slug ? `https://artificialanalysis.ai/models/${encodeURIComponent(m.slug)}` : null;
  $("detail").innerHTML = `<div class="name" style="color:${modelTone(m).color}"><span>${escapeHTML(m.name)}</span>` +
    (m.creator ? `<span class="detail-meta">${escapeHTML(m.creator)}</span>` : "") +
    (m.released ? `<span class="detail-pill">${escapeHTML(m.released)}</span>` : "") +
    (modelUrl ? `<a class="detail-link" href="${modelUrl}" target="_blank" rel="noopener noreferrer">Model page ↗</a>` : "") +
    `</div><div class="detail-kpis">` +
    items.map(([k, v]) => `<div class="kpi"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("") +
    `</div>`;
}

function renderComparison() {
  const models = state.compare.map((i) => D.models[i]);
  const container = $("vs-result");
  container.replaceChildren();
  $("compare-count").textContent = `${models.length} / 4`;
  $("jump-compare").textContent = `VS ${models.length}/4 ↓`;
  $("jump-compare").disabled = models.length < 2;
  $("clear-favorites").disabled = favorites.size === 0;
  $("clear-compare-top").disabled = models.length === 0;
  $("clear-compare").disabled = models.length === 0;
  container.classList.toggle("is-empty", models.length < 2);
  if (models.length < 2) {
    const message = document.createElement("div"); message.className = "empty";
    message.textContent = models.length ? `${models[0].name} selected. Check another model.` : "Check 2 to 4 models in the VS column to compare.";
    container.append(message); return;
  }
  const table = document.createElement("table");
  const header = table.createTHead().insertRow();
  const label = document.createElement("th"); label.textContent = "Metric"; header.append(label);
  for (const model of models) {
    const th = document.createElement("th"); th.textContent = model.name;
    th.style.color = modelTone(model).color; header.append(th);
  }
  const body = table.createTBody();
  for (const { head, key, high } of D.metrics) {
    const row = body.insertRow(); const label = row.insertCell(); label.textContent = head; label.title = metric(key).help;
    const values = models.map((m) => m[key]).filter((v) => v != null);
    const ranked = [...new Set(values)].sort((a, b) => high ? b - a : a - b);
    const fastest = key === "time" ? Math.min(...values) : null;
    for (const model of models) {
      const value = model[key], cell = row.insertCell();
      const shared = key === "agentic" && value != null && model.lb_shared;
      cell.textContent = value == null ? "–" : fmt[key](value) + (shared ? "*" : "");
      if (value == null) cell.title = "No data";
      else if (ranked.length === 1) cell.title = values.length > 1 ? "Tie among available values" : "Only available value";
      else {
        const rank = ranked.indexOf(value), last = ranked.length - 1;
        cell.className = rank === 0 ? "winner" : rank === last ? "rank-last" :
          rank / last <= .5 ? "rank-middle-good" : "rank-middle-poor";
        cell.title = `Rank ${rank + 1} of ${ranked.length}`;
        if (values.filter((v) => v === value).length > 1) cell.title += " · Tie";
      }
      if (shared) cell.title += " · Model-level score (shared across efforts)";
      if (key === "time" && value != null && fastest > 0 && value > fastest) {
        cell.title += ` · ${((value / fastest - 1) * 100).toFixed(1)}% slower than fastest`;
      }
      if (value != null) cell.setAttribute("aria-label", `${cell.textContent}, ${cell.title}`);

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

let recommendationCache;
function renderRecommendations(models = matchingModels()) {
  if (recommendationCache && recommendationCache.weight === state.costWeight &&
      models.length === recommendationCache.models.length &&
      models.every((model, i) => model === recommendationCache.models[i])) return;
  recommendationCache = { weight: state.costWeight, models: [...models] };
  const ranked = recommended(models);
  const slider = $("cost-weight");
  slider.value = String(state.costWeight);
  slider.style.setProperty("--pct", `${state.costWeight}%`);
  $("weight-label").textContent = `Cost ${state.costWeight}% · Time ${100 - state.costWeight}%`;
  $("recommendation-summary").textContent = `Top 5 of ${ranked.length} matching models · No time limit · ${models.length - ranked.length} missing valid cost/time`;
  const container = $("recommendations-result");
  container.replaceChildren();
  if (!ranked.length) {
    const empty = document.createElement("div"); empty.className = "empty";
    empty.textContent = "No matching models with valid cost and time. Adjust the filters.";
    container.append(empty); return;
  }
  const table = document.createElement("table"), header = table.createTHead().insertRow();
  for (const name of ["#", "Model", "Cost", "Time", "Value"]) {
    const th = document.createElement("th"); th.textContent = name;
    if (name === "Value") th.title = "Cost/time efficiency; higher is better. Slow responses are penalized.";
    header.append(th);
  }
  const body = table.createTBody();
  ranked.slice(0, 5).forEach(({ model, value }, index) => {
    const row = body.insertRow();
    for (const [column, text] of [String(index + 1), model.name, fmt.cost(model.cost), fmt.time(model.time), value.toFixed(1)].entries()) {
      const cell = row.insertCell(); cell.textContent = text;
      if (column === 1) { const tone = modelTone(model); cell.className = `model ${tone.cls}`.trim(); cell.style.color = tone.color; cell.title = model.name; }
      if (column === 4 && value === ranked[0].value) cell.className = "winner";
    }
  });
  container.append(table);
}

$("cost-weight").addEventListener("input", (e) => {
  state.costWeight = Number(e.target.value); renderRecommendations(); saveSettings();
});

$("clear-compare").addEventListener("click", () => { state.compare = []; updateComparisonRows(); });
$("clear-compare-top").addEventListener("click", () => { state.compare = []; updateComparisonRows(); });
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
$("head").addEventListener("click", (e) => {
  const th = e.target.closest("th[data-k]"); if (!th) return;
  const k = th.dataset.k;
  if (state.multi) {
    const existing = state.sortKeys.find((s) => s.key === k);
    if (existing) existing.desc = !existing.desc;
    else state.sortKeys.push({ key: k, desc: false });
    state.sort = state.sortKeys[0].key; state.desc = state.sortKeys[0].desc;
  } else { state.desc = state.sort === k ? !state.desc : false; state.sort = k; }
  render();
});
$("multi-sort").addEventListener("change", (e) => {
  state.multi = e.target.checked;
  state.sortKeys = [{ key: state.sort, desc: state.desc }]; render();
});
$("body").addEventListener("click", (e) => {
  if (e.target.closest("[data-compare], [data-favorite]")) return;
  const tr = e.target.closest("tr[data-i]"); if (!tr) return;
  selectModel(+tr.dataset.i);
});
$("body").addEventListener("keydown", (e) => {
  if (e.target.matches("tr[data-i]") && ["Enter", " "].includes(e.key)) { e.preventDefault(); selectModel(+e.target.dataset.i); }
});
$("released").addEventListener("change", (e) => { state.released = e.target.value; state.sel = null; render(); });
$("top").addEventListener("change", (e) => { state.top = +e.target.value; render(); });
$("q").addEventListener("input", (e) => { state.q = e.target.value; scheduleRender(); });
for (const { id, key, options, available } of MINIMUMS) {
  const select = $(id);
  select.disabled = !available;
  for (const value of options) select.add(new Option(value === 0 ? "Any" : String(value), String(value)));
  select.value = String(state[key]);
  select.addEventListener("change", () => {
    state[key] = Number(select.value); state.sel = null; render();
  });
}
$("reset-scores").addEventListener("click", () => {
  for (const { id, key } of MINIMUMS) { state[key] = 0; $(id).value = "0"; }
  state.sel = null;
  render();
  settingsFeedback("reset-scores", "Minimum scores set to Any");
});
$("reset-filters").addEventListener("click", () => {
  Object.assign(state, { maker: "all", makers: [], makerMulti: false, top: 20, q: "", min: 40, terminalMin: 0, agenticMin: 0, released: "latest", sort: "cost", desc: false, sel: null, compare: [], multi: false, sortKeys: [{ key: "cost", desc: false }], costWeight: 60 });
  let defaults = null;
  try { defaults = localStorage.getItem(DEFAULT_KEY); } catch { /* Built-in defaults remain available. */ }
  restoreSettings(defaults, false);
  favorites.clear();
  try {
    const saved = JSON.parse(defaults);
    if (Array.isArray(saved?.favorites)) {
      for (const id of saved.favorites) if (typeof id === "string") favorites.add(id);
    }
  } catch { /* Older or missing defaults restore an empty favorites list. */ }
  saveFavorites();
  state.compare = []; state.sel = null;
  for (const [id, value] of [...MINIMUMS.map((f) => [f.id, state[f.key]]), ["top", state.top]]) {
    const select = $(id);
    if (![...select.options].some((o) => o.value === String(value))) select.add(new Option(value.toFixed(1), String(value)));
    select.value = String(value);
  }
  $("q").value = state.q;
  renderTabs(); render();
  settingsFeedback("reset-filters", "Defaults restored · VS cleared");
});
let settingsNotice;
const feedbackTimers = new Map();
function settingsFeedback(buttonId, message, failed = false) {
  const button = $(buttonId), status = $("settings-status");
  clearTimeout(feedbackTimers.get(buttonId));
  button.classList.remove("feedback-success", "feedback-error");
  void button.offsetWidth;
  button.classList.add(failed ? "feedback-error" : "feedback-success");
  feedbackTimers.set(buttonId, setTimeout(() => {
    button.classList.remove("feedback-success", "feedback-error");
    feedbackTimers.delete(buttonId);
  }, 1300));
  status.classList.toggle("feedback-error", failed);
  status.textContent = message;
  clearTimeout(settingsNotice);
  settingsNotice = setTimeout(() => { status.textContent = ""; }, 3000);
}
$("save-defaults").addEventListener("click", () => {
  try {
    localStorage.setItem(DEFAULT_KEY, JSON.stringify({ ...settingsSnapshot(), favorites: [...favorites], compare: [] }));
    settingsFeedback("save-defaults", "Defaults saved");
  } catch { settingsFeedback("save-defaults", "Could not save defaults in this browser.", true); }
});

const BENCH_LINKS = [
  ["Artificial Analysis", D.sources.aa, "Leaderboard & pricing"],
  ["LiveBench", D.sources.lb, "Agentic & coding"],
  ["Chatbot Arena", D.sources.arena, "Human preference"],
  ["SWE-bench", D.sources.swe, "Real-world coding"],
].filter(([, url]) => url);
const linksMenu = $("links-menu"), linksTrigger = $("links-trigger"), linksPopover = $("links-popover");
linksPopover.innerHTML = BENCH_LINKS.map(([label, url, desc]) =>
  `<a class="bench-link" role="menuitem" href="${url}" target="_blank" rel="noopener noreferrer"><span>${escapeHTML(label)}<small>${escapeHTML(desc)}</small></span><span class="ext" aria-hidden="true">↗</span></a>`
).join("");
let linksCloseTimer;
const setLinksOpen = (open) => {
  clearTimeout(linksCloseTimer);
  linksPopover.hidden = !open;
  linksTrigger.setAttribute("aria-expanded", String(open));
};
linksMenu.addEventListener("mouseenter", () => setLinksOpen(true));
linksMenu.addEventListener("mouseleave", () => { linksCloseTimer = setTimeout(() => setLinksOpen(false), 120); });
linksTrigger.addEventListener("click", (e) => { e.stopPropagation(); setLinksOpen(linksPopover.hidden); });
linksPopover.addEventListener("click", () => setLinksOpen(false));
document.addEventListener("click", (e) => { if (!e.target.closest("#links-menu")) setLinksOpen(false); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !linksPopover.hidden) { setLinksOpen(false); linksTrigger.focus(); } });
$("sub").innerHTML = `Collected ${D.fetched} · <a href="${D.sources.aa}" target="_blank" rel="noopener noreferrer">Artificial Analysis</a>` +
  (D.lbDate ? ` · <a href="${D.sources.lb}" target="_blank" rel="noopener noreferrer">LiveBench</a>` : " · LiveBench unavailable") +
  ` · <a href="https://github.com/savvy773/ai-analysis/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT License</a>` +
  D.warnings.map((w) => ` · <strong>${escapeHTML(w)}</strong>`).join("");
$("q").value = state.q;
if (![...$("top").options].some((o) => +o.value === state.top)) $("top").add(new Option(state.top === 0 ? "All" : String(state.top), state.top));
$("top").value = String(state.top);
renderTabs(); render();
</script>
</body>
</html>
"""
