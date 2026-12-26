"""리더보드 수집·파싱·선별. 화면(HTML/표)과 무관한 데이터 계층."""
import csv
import gzip
import io
import json
import math
import os
import re
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

URL = os.environ.get("AA_URL", "https://artificialanalysis.ai/leaderboards/models")
DATES_URL = os.environ.get("AA_DATES_URL", "https://artificialanalysis.ai/models/comparisons")
LB_URL = os.environ.get("LB_URL", "https://livebench.ai")
DESIGN_3D_URL = os.environ.get("DESIGN_3D_URL", "https://www.designarena.ai/leaderboard/3d")
# src/ai_analysis/data.py → 프로젝트 루트
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = Path(os.environ.get("AA_CACHE_DIR", PROJECT_ROOT / ".cache"))
CACHE_FILE = CACHE_DIR / "models.json"
# 리더보드에서 내려간 모델의 마지막 값 (한 줄에 모델 하나, Git에 남긴다)
HISTORY_FILE = PROJECT_ROOT / "history.jsonl"
CACHE_TTL_HOURS = float(os.environ.get("AA_CACHE_TTL_HOURS", "6"))

# 제조사 탭: 키 → (표시 이름, 사이트의 modelCreatorName). other는 나머지 전부
MAKERS = {
    "all": ("All", None),
    "google": ("Google", "Google"),
    "claude": ("Anthropic", "Anthropic"),
    "openai": ("OpenAI", "OpenAI"),
    "other": ("Etc", None),
}
NAMED_CREATORS = {c for _, c in MAKERS.values() if c}

# 정렬 키: 이름 → (값 키, 높을수록 좋은가)
SORTS = {
    "cost": ("cost", False),
    "time": ("time", False),
    "score": ("score", True),
    "tb": ("tb", True),
    "fcode": ("fcode", True),
    "agentic": ("agentic", True),
    "autobench": ("autobench", True),
    "threed": ("threed", True),
    "no_halluc": ("no_halluc", True),
}

# 출시 시기 필터: latest = 브랜드별 최신 두 버전, prev = latest + 바로 앞 세대, 숫자 = 최근 N개월(30일 단위)
RELEASED = ("latest", "prev", "6", "12", "all")
# 출시 후 이 기간(약 6개월)에는 아직 없는 점수를 미달로 보지 않는다 (LiveBench 등은 늦게 올라오거나 빠진다)
NEW_MODEL_DAYS = 180
# 다른 등급의 새 버전에 밀려 숨지 않도록 버전을 따로 세는 등급
OWN_LINES = ("claude opus",)

EFFORTS = {"minimal", "low", "medium", "high", "xhigh", "max"}
# 이름 정규화 때 버리는 토큰 (사이트마다 붙이는 수식어)
NOISE = {"effort", "thinking", "auto", "with", "fallback", "default", "reasoning", "preview"}


@dataclass(slots=True)
class Model:
    name: str
    creator: str
    score: float
    cost: float
    time: float | None
    tb: float | None
    tps: float | None
    ttft: float | None
    price_in: float | None
    price_out: float | None
    context: int | None
    agentic: float | None = None  # LiveBench Agentic Coding
    lb_shared: bool = False  # LiveBench 2.0 대표 점수가 effort별로 공유됨
    lb_effort: str | None = None  # LiveBench가 실제로 잰 effort
    fcode: float | None = None  # FrontierCode: 실제 저장소의 여러 파일 수정 (0..1)
    autobench: float | None = None  # AutomationBench: 업무용 앱 자동화 (0..1)
    threed: float | None = None  # DesignArena 3D Elo
    threed_shared: bool = False  # DesignArena 3D 대표 점수가 effort별로 공유됨
    no_halluc: float | None = None  # AA Omniscience Non-Hallucination (0..1)
    released: str | None = None  # 출시일 YYYY-MM-DD
    slug: str | None = None  # Artificial Analysis 모델 페이지 슬러그
    archived: str | None = None  # 리더보드에서 내려가 마지막 값을 기록한 날 YYYY-MM-DD
    old: bool = False  # 같은 브랜드의 최신 두 버전보다 오래됨
    previous: bool = False  # 보이는 라인의 최신 버전 바로 앞 세대

    def get(self, key: str):
        return getattr(self, key)


def fetch(url: str = URL) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
        if resp.headers.get("Content-Encoding", "").lower() == "gzip":
            raw = gzip.decompress(raw)
        return raw.decode("utf-8", errors="replace")


def model_key(name: str) -> tuple[str, str | None]:
    """사이트마다 다른 모델 이름을 (기본 이름, effort)로 맞춘다.

    "Claude Opus 5.5 (xhigh with fallback)" / "claude-opus-5-5-xhigh-effort" → ("claude-opus-5-5", "xhigh")
    """
    tokens = re.split(r"[^a-z0-9]+", name.lower())
    tokens = [t for t in tokens if t and t not in NOISE and not re.fullmatch(r"\d+k|\d{8}", t)]
    effort = next((t for t in reversed(tokens) if t in EFFORTS), None)
    return "-".join(t for t in tokens if t not in EFFORTS), effort


def livebench_sources(bundle: str) -> list[tuple[str, str, str]]:
    """최신순 (표 URL, 카테고리 URL, 표 날짜). LiveBench 2.0(data/YYYYMMDD/) 다음에 v1(v1/table_YYYY_MM_DD)."""
    v2 = sorted(set(re.findall(r'"(20\d{6})"', bundle)), reverse=True)
    v1 = sorted(set(re.findall(r"20\d\d-\d\d-\d\d", bundle)), reverse=True)
    sources = [(f"{LB_URL}/data/{r}/table.csv", f"{LB_URL}/data/{r}/categories.json", f"{r[:4]}-{r[4:6]}-{r[6:]}") for r in v2]
    for date in v1[:40]:
        tag = date.replace("-", "_")
        for base in (f"{LB_URL}/v1", LB_URL):
            sources.append((f"{base}/table_{tag}.csv", f"{base}/categories_{tag}.json", date))
    return sources


def fetch_livebench() -> tuple[dict[str, dict], str]:
    """LiveBench 최신 표 → {"base|effort": {"agentic": ..}}, 표 날짜."""
    index = fetch(f"{LB_URL}/")
    bundle = fetch(f"{LB_URL}/" + re.search(r"static/js/main\.[0-9a-f]+\.js", index).group(0))
    for table_url, categories_url, date in livebench_sources(bundle):
        try:
            table = fetch(table_url)
            categories = json.loads(fetch(categories_url))
        except (OSError, json.JSONDecodeError):
            continue  # 표가 없는 날짜(모델 출시일 등)
        if not isinstance(categories, dict):
            raise ValueError("LiveBench 카테고리 형식이 올바르지 않습니다.")
        # "_overall_weights" 같은 메타 키는 카테고리가 아니다
        categories = {k: v for k, v in categories.items() if not k.startswith("_")}
        if any(not isinstance(tasks, list) or any(not isinstance(task, str) for task in tasks)
               for tasks in categories.values()):
            raise ValueError("LiveBench 카테고리 형식이 올바르지 않습니다.")
        reader = csv.DictReader(io.StringIO(table))
        if not reader.fieldnames or "model" not in reader.fieldnames:
            raise ValueError("LiveBench CSV에 model 열이 없습니다.")
        # 2.0은 "Agentic Coding" 대신 "Long Agentic"
        agentic = next((c for c in ("Agentic Coding", "Long Agentic") if c in categories), None)
        # 표에는 effort가 없고, 모델당 어느 effort로 쟀는지는 번들의 모델 정보에만 있다
        measured = dict(re.findall(r'"([^"]+)":\{displayName:"[^"]*"[^{}]*?\beffort:"([a-z]+)"', bundle))
        scores = {}
        for row in reader:
            if not row.get("model"):
                raise ValueError("LiveBench CSV에 모델명이 없는 행이 있습니다.")
            def avg(cat: str | None) -> float | None:
                vals = [v for t in categories.get(cat, []) if (v := numeric(row.get(t))) is not None]
                return sum(vals) / len(vals) if vals else None
            base, effort = model_key(row["model"])
            scores[f"{base}|{effort}"] = {"agentic": avg(agentic)}
            if row["model"] in measured:
                scores[f"{base}|{effort}"]["effort"] = measured[row["model"]]
        return scores, date
    raise ValueError("LiveBench 표를 찾지 못했습니다.")


def parse_designarena(html: str, category: str = "3d") -> dict[str, float]:
    """DesignArena 리더보드 HTML → {"base|effort": elo}."""
    text = html.replace('\\"', '"')
    decoder = json.JSONDecoder()
    match = re.search(rf'"category":"{re.escape(category)}"[^{{]*?"data":(\[\{{"modelId":)', text)
    if match:
        start = match.start(1)
    else:
        fallback = re.search(r'"data":(\[\{"modelId":)', text)
        if not fallback:
            raise ValueError("DesignArena 표를 찾지 못했습니다.")
        start = fallback.start(1)
    try:
        rows, _ = decoder.raw_decode(text, start)
    except json.JSONDecodeError as e:
        raise ValueError("DesignArena 데이터 형식이 올바르지 않습니다.") from e
    scores: dict[str, float] = {}
    for row in rows:
        if not isinstance(row, dict) or not row.get("modelId"):
            continue
        elo = numeric(row.get("elo"))
        if elo is None:
            continue
        base, effort = model_key(str(row["modelId"]))
        if base:
            scores.setdefault(f"{base}|{effort}", elo)
    if not scores:
        raise ValueError("DesignArena 점수를 찾지 못했습니다.")
    return scores


def fetch_designarena() -> dict[str, float]:
    """DesignArena 3D 리더보드 수집."""
    return parse_designarena(fetch(DESIGN_3D_URL), category="3d")


def parse_release_dates(html: str) -> dict[str, str]:
    """Artificial Analysis HTML에서 release slug → YYYY-MM-DD 출시일 매핑을 추출한다."""
    text = html.replace('\\"', '"')
    return dict(re.findall(r'"slug":"([^"]+)"[^{}]*?"releaseDate":"(\d{4}-\d\d-\d\d)"', text))


def parse(html: str) -> list[dict]:
    # 페이지에 내장된 Next.js 데이터: 모델 객체 (scores 같은 중첩 객체 포함).
    # 예전엔 {\"slug\":...}, 지금은 {\"id\":\"<uuid>\",\"release\":{\"slug\":...},...} (effort별로 id가 다르다)
    text = html.replace('\\"', '"')
    decoder = json.JSONDecoder()
    raw_models: dict[str, dict] = {}
    for match in re.finditer(r'\{"slug":|\{"id":"[0-9a-f-]{36}","release":', text):
        try:
            obj, _ = decoder.raw_decode(text, match.start())
        except json.JSONDecodeError:
            continue
        raw_models.setdefault(obj.get("slug") or obj["id"], {}).update(obj)
    # 출시일은 모델 객체가 아니라 검색·비교용 목록("slug":..,"releaseDate":..)에 있다
    dates = parse_release_dates(text)
    for m in raw_models.values():
        if not m.get("releaseDate"):
            date = dates.get((m.get("release") or m).get("slug"))
            if date:
                m["releaseDate"] = date
    return [m for m in raw_models.values() if m.get("intelligenceIndex") is not None]


def line_version(key: str) -> tuple[tuple[str, ...], tuple[int, ...]]:
    """"claude-opus-5-5" → (("claude", "opus"), (5, 5)). 같은 라인끼리 버전을 비교할 때 쓴다."""
    tokens = key.split("-")
    return tuple(t for t in tokens if not t.isdigit()), tuple(int(t) for t in tokens if t.isdigit())


def release_slug(m: dict) -> str | None:
    return (m.get("release") or m).get("slug")


def write_atomic(path: Path, text: str) -> None:
    """옆에 다 쓴 뒤 바꿔치기해, 도중에 끊겨도 원래 파일이 반쯤 잘리지 않게 한다."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def load_history() -> list[dict]:
    """읽을 수 없는 줄만 건너뛴다. 파일 자체를 못 읽으면 오류를 내, 빈 기록으로 덮어쓰지 않게 한다."""
    try:
        lines = HISTORY_FILE.read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return []
    history = []
    for line in lines:
        try:
            m = json.loads(line)
        except ValueError:
            continue
        if isinstance(m, dict) and m.get("id"):
            history.append(m)
    return history


def update_history(current: list[dict], cached: list[dict]) -> list[dict]:
    """직전 수집(cached)에는 있었는데 리더보드에서 사라진 모델의 마지막 값을 기록하고, 지금 없는 모델의 기록을 돌려준다."""
    live = {release_slug(m) for m in current}
    history = {m["id"]: m for m in load_history()}
    gone = [m for m in cached if m.get("id") and release_slug(m) not in live]
    if gone:
        today = datetime.now(UTC).date().isoformat()
        history |= {m["id"]: m | {"archived": today} for m in gone}
        lines = (json.dumps(m, ensure_ascii=False, separators=(",", ":")) for m in history.values())
        write_atomic(HISTORY_FILE, "\n".join(lines) + "\n")
    return [m for m in history.values() if release_slug(m) not in live]


def numeric(value) -> float | None:
    """Next.js 누락 값($undefined 등)을 제외하고 유한한 수만 반환한다."""
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def first_numeric(m: dict, *keys: str) -> float | None:
    """키 이름이 바뀐 값: 앞 키부터 처음 나오는 유효한 수."""
    return next((v for k in keys if (v := numeric(m.get(k))) is not None), None)


def bench_key(raw: list[dict], bench: str) -> str | None:
    """가장 많은 모델이 가진 벤치마크 버전의 scores 키 (같으면 최신).

    새 모델은 최신 버전 점수만 받으므로 버전을 고정하면 빠진다. 버전끼리는 비교할 수 없어 하나만 쓴다.
    """
    counts = Counter(k for m in raw for k, v in (m.get("scores") or {}).items()
                     if re.fullmatch(rf"{bench}-\d+-\d+", k) and numeric(v) is not None)
    return max(counts, key=lambda k: (counts[k], [int(n) for n in k.split("-")[1:]]), default=None)


def version(name: str) -> tuple[str, tuple[int, ...]] | None:
    """"GPT-6.3 Astra (max)" → ("gpt", (6, 3)). 크기(120b)·날짜(1017)는 버전이 아니며, 버전이 없으면 None."""
    brand = re.match(r"[A-Za-z]+", name)
    number = re.search(r"(?<![\d.])\d{1,2}(?:\.\d+)?(?![\w.])", name.split(" (")[0])
    if not brand or not number:
        return None
    major, _, minor = number.group().partition(".")
    line = next((l for l in OWN_LINES if name.lower().startswith(l)), brand.group().lower())
    return line, (int(major), int(minor or 0))


def mark_old(models: list[Model]) -> None:
    """브랜드별로 버전을 줄 세워 최신 두 버전보다 뒤에 있는 모델에 표시한다.

    출시일이 있으면 같은 브랜드 내 최신 출시일 순을 우선해 버전 번호가 낮은 새 라인업(예: Fable 5.2)이 숨지 않게 한다.
    보이는 라인(예: Claude Opus)의 최신 버전 바로 앞 버전은 세대 비교용으로 따로 표시한다.
    """
    versions: dict[str, dict[tuple[int, ...], str]] = {}
    for m in models:
        if not m.archived and (v := version(m.name)):
            line_vers = versions.setdefault(v[0], {})
            cur = line_vers.get(v[1], "")
            if m.released and m.released > cur:
                line_vers[v[1]] = m.released
            else:
                line_vers.setdefault(v[1], cur)
    newest = {
        line: set(sorted(vers, key=lambda ver: (vers[ver], ver))[-2:])
        for line, vers in versions.items()
    }
    for m in models:
        v = version(m.name)
        m.old = bool(m.archived) or (bool(v) and v[1] not in newest[v[0]])
    lines: dict[tuple[str, ...], dict[tuple[int, ...], list[Model]]] = {}
    for m in models:
        line, ver = line_version(model_key(m.name)[0])
        lines.setdefault(line, {}).setdefault(ver, []).append(m)
    for vers in lines.values():
        latest, *previous = sorted(vers, reverse=True)
        if previous and not all(m.old for m in vers[latest]):
            for m in vers[previous[0]]:
                m.previous = True


def _canonical_lb_key(base: str) -> tuple[str, ...]:
    """버전 끝 .0 / -1-0 및 토큰 순서 차이를 정규화한 LiveBench 보조 매칭 키."""
    tokens = [t for t in base.split("-") if t]
    while len(tokens) >= 2 and tokens[-1] == "0" and tokens[-2].isdigit():
        if tokens[-2] == "1" and (len(tokens) < 3 or not tokens[-3].isdigit()):
            tokens = tokens[:-2]
        else:
            tokens = tokens[:-1]
    return tuple(sorted(tokens))


def _canonical_map(table: dict[str, object]) -> dict[tuple[str, ...], object]:
    by_canon: dict[tuple[str, ...], list[object]] = {}
    for k, val in table.items():
        base, _, effort = k.partition("|")
        if effort == "None" and base:
            by_canon.setdefault(_canonical_lb_key(base), []).append(val)
    return {ck: vals[0] for ck, vals in by_canon.items() if len(vals) == 1}


def _lookup_shared(table: dict[str, object], canonical: dict[tuple[str, ...], object],
                   base: str, effort: str | None, creator: str):
    exact = table.get(f"{base}|{effort}")
    if exact is not None:
        return exact, False
    val = table.get(f"{base}|None")
    if val is None:
        val = canonical.get(_canonical_lb_key(base))
    if val is None and creator:
        creator_tokens = [t for t in re.split(r"[^a-z0-9]+", creator.lower()) if t]
        base_tokens = [t for t in base.split("-") if t]
        if creator_tokens and len(base_tokens) > len(creator_tokens) and base_tokens[:len(creator_tokens)] == creator_tokens:
            val = canonical.get(_canonical_lb_key("-".join(base_tokens[len(creator_tokens):])))
    return val, bool(effort and val is not None)


def to_models(raw: list[dict], livebench: dict[str, dict] | None = None,
              designarena: dict[str, float] | None = None) -> list[Model]:
    livebench = livebench or {}
    designarena = designarena or {}
    canonical_lb = _canonical_map(livebench)
    canonical_da = _canonical_map(designarena)
    tb_key, fcode_key = bench_key(raw, "terminalbench"), bench_key(raw, "frontiercode")
    out = []
    for m in raw:
        cost = numeric(m.get("intelligenceIndexCostPerTask"))
        score = numeric(m.get("intelligenceIndex"))
        if cost is None or cost <= 0 or score is None:
            continue
        name = m.get("shortName") or m.get("name") or m.get("slug") or m["id"]
        creator = m.get("modelCreatorName", "")
        base, effort = model_key(name)
        # LiveBench 2.0은 effort 없이 모델당 한 줄이라 기본 이름으로도 찾되, effort별 공유 여부를 기록한다
        lb_raw, lb_fallback = _lookup_shared(livebench, canonical_lb, base, effort, creator)
        lb = lb_raw if isinstance(lb_raw, dict) else {}
        lb_effort = lb.get("effort")
        lb_shared = lb_fallback and numeric(lb.get("agentic")) is not None and effort != lb_effort
        da_raw, da_fallback = _lookup_shared(designarena, canonical_da, base, effort, creator)
        threed = numeric(da_raw)
        threed_shared = da_fallback and threed is not None
        context = numeric(m.get("contextWindowTokens"))
        out.append(Model(
            name=name.replace(" (with fallback)", "").replace(" with fallback", ""),
            creator=creator,
            score=score,
            cost=cost,
            # 예전 키 → 지금 키 (응답 시간은 이제 Intelligence Index 과제당 시간)
            time=first_numeric(m, "medianEndToEndResponseTimeSeconds", "intelligenceIndexTimePerTask"),
            # 예전엔 최상위 terminalBench40, 지금은 scores["terminalbench-<버전>"]
            tb=numeric(m.get("terminalBench40")) if m.get("terminalBench40") is not None
            else numeric((m.get("scores") or {}).get(tb_key)),
            tps=first_numeric(m, "medianOutputTokensPerSecond", "outputSpeed"),
            ttft=first_numeric(m, "medianTimeToFirstTokenSeconds", "timeToFirstToken"),
            price_in=numeric(m.get("price1mInputTokens")),
            price_out=numeric(m.get("price1mOutputTokens")),
            context=int(context) if context is not None else None,
            agentic=numeric(lb.get("agentic")),
            lb_shared=lb_shared,
            lb_effort=lb_effort,
            fcode=numeric((m.get("scores") or {}).get(fcode_key)),
            autobench=numeric((m.get("scores") or {}).get("automationbench-aa")),
            threed=threed,
            threed_shared=threed_shared,
            no_halluc=numeric((m.get("scores") or {}).get("omniscience-non-hallucination")),
            released=m.get("releaseDate"),
            slug=release_slug(m),
            archived=m.get("archived"),
        ))
    mark_old(out)
    return out


def coverage_warnings(models: list[Model]) -> list[str]:
    """원본 형식이 바뀌면 값이 조용히 비므로, 거의 모든 모델에 있어야 할 지표가 10% 넘게 비면 알린다."""
    warnings = [*source_warnings]
    models = [m for m in models if not m.archived]
    for label, key in (("Time", "time"), ("Terminal", "tb"), ("Release date", "released")):
        missing = sum(m.get(key) is None for m in models)
        if missing > len(models) * 0.1:
            warnings.append(f"{label} missing for {missing}/{len(models)} models; the source format may have changed")
    return warnings


# 이번 수집에서 받지 못해 저장된 값을 쓴 출처 (load가 채우고 coverage_warnings가 알린다)
source_warnings: list[str] = []


def read_cache() -> dict:
    try:
        data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}  # 없거나 손상된 캐시는 새로 수집해 복구한다
    return data if isinstance(data, dict) else {}


def load_cached(data: dict, max_age_hours: float = math.inf) -> tuple[list[Model], datetime, str | None] | None:
    """캐시 내용을 load와 같은 모양으로 돌려준다. 기한이 지났거나 쓸 수 없으면 None."""
    try:
        fetched_at = datetime.fromisoformat(data["fetched_at"])
        if not 0 <= (datetime.now(UTC) - fetched_at).total_seconds() < max_age_hours * 3600:
            return None
        models = to_models(data["models"] + update_history(data["models"], []), data.get("livebench"), data.get("designarena_3d"))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    return (models, fetched_at, data.get("livebench_date")) if models else None


def load(html_path: str | None = None, refresh: bool = False) -> tuple[list[Model], datetime, str | None]:
    """(모델 목록, 수집 시각 UTC, LiveBench 표 날짜). 캐시가 TTL 안이면 쓰고, 아니거나 refresh면 새로 받는다.

    받지 못한 출처는 캐시의 직전 값으로 채우고 source_warnings에 남긴다.
    """
    source_warnings.clear()
    cache = {} if html_path else read_cache()
    if not refresh and (hit := load_cached(cache, CACHE_TTL_HOURS)):
        return hit
    try:
        page = Path(html_path).read_text(encoding="utf-8") if html_path else fetch()
    except OSError:
        if not (hit := load_cached(cache)):
            raise
        source_warnings.append("Artificial Analysis unreachable; showing the last collected data")
        return hit
    raw = parse(page)
    if not raw:
        raise ValueError("모델 데이터를 찾지 못했습니다. 페이지 구조가 바뀌었을 수 있습니다.")
    models = to_models(raw)
    if not models:
        raise ValueError("유효한 모델이 없습니다. 점수·비용 데이터 형식을 확인하세요.")
    need_dates = not html_path and any(not m.get("releaseDate") for m in raw)
    livebench, lb_date, designarena = {}, None, {}

    def load_dates() -> dict[str, str]:
        try:
            return parse_release_dates(fetch(DATES_URL))
        except OSError:
            return {}

    def load_lb() -> tuple[dict[str, dict], str | None]:
        try:
            return fetch_livebench()
        except (OSError, ValueError, KeyError, TypeError, AttributeError, csv.Error):
            if cache.get("livebench"):
                source_warnings.append("LiveBench unreachable; showing its last collected scores")
            return cache.get("livebench") or {}, cache.get("livebench_date")  # 없어도 나머지 열은 보여 준다

    def load_design() -> dict[str, float]:
        try:
            return fetch_designarena()
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            if cache.get("designarena_3d"):
                source_warnings.append("DesignArena unreachable; showing its last collected scores")
            return cache.get("designarena_3d") or {}  # 없어도 나머지 열은 보여 준다

    with ThreadPoolExecutor(max_workers=3) as pool:
        dates_fut = pool.submit(load_dates) if need_dates else None
        lb_fut = pool.submit(load_lb)
        da_fut = pool.submit(load_design)
        dates = dates_fut.result() if dates_fut else {}
        livebench, lb_date = lb_fut.result()
        designarena = da_fut.result()
    if need_dates:
        dates = {release_slug(m): m.get("releaseDate") for m in cache.get("models") or []} | dates
        for m in raw:
            if not m.get("releaseDate"):
                date = dates.get(release_slug(m))
                if date:
                    m["releaseDate"] = date
    history = []
    if not html_path:
        history = update_history(raw, cache.get("models") or [])
    if livebench or designarena or need_dates or history:
        models = to_models(raw + history, livebench, designarena)
    fetched_at = datetime.now(UTC)
    if not html_path:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        write_atomic(CACHE_FILE, json.dumps({"fetched_at": fetched_at.isoformat(), "models": raw,
                                          "livebench": livebench, "livebench_date": lb_date,
                                          "designarena_3d": designarena}))
    return models, fetched_at, lb_date


def matches_maker(m: Model, maker: str) -> bool:
    if maker == "all":
        return True
    if maker == "other":
        return m.creator not in NAMED_CREATORS
    return m.creator == MAKERS[maker][1]


def days_ago(days: int) -> str:
    return (datetime.now(UTC).date() - timedelta(days=days)).isoformat()


def meets(m: Model, value: float | None, minimum: float) -> bool:
    """최소 점수 조건. 값이 없으면 새 모델만 통과한다."""
    if minimum <= 0:
        return True
    if value is None:
        return m.released is not None and m.released >= days_ago(NEW_MODEL_DAYS)
    return value >= minimum


def matches_release(m: Model, released: str) -> bool:
    if released == "all":
        return True
    if released in ("latest", "prev"):
        return not m.old or (released == "prev" and m.previous)
    return m.released is None or m.released >= days_ago(30 * int(released))


def select(models: list[Model], maker: str = "all", top: int = 20, min_score: float = 0,
           pattern: str | None = None, sort: str = "cost", reverse: bool = False,
           min_terminal: float = 0, min_agentic: float = 0, min_3d: float = 0,
           min_no_halluc: float = 0, min_fcode: float = 0, released: str = "all") -> list[Model]:
    """제조사·검색어로 거른 뒤 점수 상위 top개를 골라 sort 기준으로 나열한다."""
    rx = re.compile(pattern, re.IGNORECASE) if pattern else None
    rows = [
        m for m in models
        if m.score >= min_score and matches_maker(m, maker) and matches_release(m, released)
        and meets(m, None if m.tb is None else m.tb * 100, min_terminal)
        and meets(m, None if m.fcode is None else m.fcode * 100, min_fcode)
        and meets(m, m.agentic, min_agentic)
        and meets(m, m.threed, min_3d)
        and meets(m, None if m.no_halluc is None else m.no_halluc * 100, min_no_halluc)
        and (not rx or rx.search(f"{m.name} {m.creator}"))
    ]
    rows.sort(key=lambda m: -m.score)
    if top:
        rows = rows[:top]
    key, high = SORTS[sort]
    present = [m for m in rows if m.get(key) is not None]
    missing = [m for m in rows if m.get(key) is None]
    present.sort(key=lambda m: m.get(key), reverse=high != reverse)
    return present + missing  # 값이 없는 모델은 항상 맨 뒤


def fmt(v, spec: str, suffix: str = "", prefix: str = "") -> str:
    return "-" if v is None else f"{prefix}{v:{spec}}{suffix}"


def cells(m: Model) -> dict[str, str]:
    return {
        "cost": fmt(m.cost, ".1f", prefix="$"),
        "time": fmt(m.time, ".0f", "s"),
        "score": fmt(m.score, ".1f"),
        "tb": fmt(None if m.tb is None else m.tb * 100, ".1f"),
        "fcode": fmt(None if m.fcode is None else m.fcode * 100, ".1f"),
        "agentic": fmt(m.agentic, ".1f"),
        "autobench": fmt(None if m.autobench is None else m.autobench * 100, ".1f"),
        "threed": fmt(m.threed, ".0f"),
        "no_halluc": fmt(None if m.no_halluc is None else m.no_halluc * 100, ".0f"),
    }
