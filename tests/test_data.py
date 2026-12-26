"""공개 페이지의 Next.js 누락 값 때문에 표 생성이 중단된 오류의 회귀 검사."""
import math
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

from ai_analysis import data as d


class SourceNumbersTest(unittest.TestCase):
    def test_empty_conversion_does_not_replace_cache_or_fetch_livebench(self):
        raw = [{"slug": "invalid", "intelligenceIndex": 45, "intelligenceIndexCostPerTask": "$undefined"}]
        with (patch.object(d, "fetch", return_value="source"),
              patch.object(d, "parse", return_value=raw),
              patch.object(d, "fetch_livebench") as livebench,
              patch.object(d, "fetch_designarena") as designarena,
              patch.object(d.Path, "write_text") as write):
            with self.assertRaisesRegex(ValueError, "유효한 모델이 없습니다"):
                d.load(refresh=True)
        livebench.assert_not_called()
        designarena.assert_not_called()
        write.assert_not_called()

    def test_nextjs_missing_values_do_not_break_model_conversion(self):
        html = (
            r'{\"slug\":\"missing-cost\",\"intelligenceIndex\":45,\"intelligenceIndexCostPerTask\":\"$undefined\"}'
            r'{\"slug\":\"valid\",\"intelligenceIndex\":45,\"intelligenceIndexCostPerTask\":0.2,\"medianEndToEndResponseTimeSeconds\":\"$undefined\",\"medianOutputTokensPerSecond\":\"$undefined\",\"medianTimeToFirstTokenSeconds\":\"$undefined\",\"terminalBench40\":0}'
        )
        models = d.to_models(d.parse(html))
        self.assertEqual([model.name for model in models], ["valid"])
        model = models[0]
        self.assertEqual(model.cost, 0.2)
        self.assertIsNone(model.time)
        self.assertIsNone(model.tps)
        self.assertIsNone(model.ttft)
        self.assertEqual(d.cells(model)["time"], "-")
        self.assertEqual(d.cells(model)["tb"], "0.0")

    def test_nested_scores_object_is_parsed(self):
        html = r'{\"slug\":\"nested\",\"intelligenceIndex\":45,\"scores\":{\"terminalbench-4-0\":0.25},\"intelligenceIndexCostPerTask\":0.2}'
        models = d.to_models(d.parse(html))
        self.assertEqual([model.name for model in models], ["nested"])
        self.assertEqual(models[0].tb, 0.25)

    def test_terminal_uses_one_version_covering_most_models(self):
        def models(*scores):
            return d.to_models([{"slug": f"m{i}", "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.2, "scores": s}
                                for i, s in enumerate(scores)])
        old, new, next_ = "terminalbench-4-0", "terminalbench-4-1", "terminalbench-4-10"
        # 새 모델은 4.1만 있다 → 모두 4.1
        self.assertEqual([m.tb for m in models({old: 0.5, new: 0.4}, {new: 0.6})], [0.4, 0.6])
        # 막 나온 버전이 일부 모델에만 있으면 아직 바꾸지 않고, 모두 갖추면 최신(숫자 비교)으로 바꾼다
        self.assertEqual([m.tb for m in models({new: 0.4, next_: 0.3}, {new: 0.6})], [0.4, 0.6])
        self.assertEqual([m.tb for m in models({new: 0.4, next_: 0.3}, {new: 0.6, next_: 0.2})], [0.3, 0.2])

    def test_warns_when_an_expected_metric_goes_missing(self):
        raw = [{"slug": f"m{i}", "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.2,
                "intelligenceIndexTimePerTask": 10, "releaseDate": "2026-12-01", "scores": {"terminalbench-4-1": 0.5}} for i in range(10)]
        self.assertEqual(d.coverage_warnings(d.to_models(raw)), [])
        raw[0]["scores"] = {}
        self.assertEqual(d.coverage_warnings(d.to_models(raw)), [])  # 한두 개는 정상
        raw[1]["scores"] = {}
        self.assertRegex(d.coverage_warnings(d.to_models(raw))[0], r"^Terminal missing for 2/10")

    def test_agentic_minimum_excludes_low_and_unscored_models(self):
        raw = [{"slug": s, "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.2} for s in ("a", "b", "c")]
        models = d.to_models(raw, {"a|None": {"agentic": 70}, "b|None": {"agentic": 69.9}})
        self.assertEqual([m.name for m in d.select(models, min_agentic=70)], ["a"])
        self.assertEqual(len(d.select(models)), 3)

    def test_new_models_pass_minimums_until_their_scores_arrive(self):
        new, past = ((datetime.now(UTC).date() - timedelta(days=n)).isoformat() for n in (d.NEW_MODEL_DAYS - 1, d.NEW_MODEL_DAYS + 1))
        raw = [{"slug": s, "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.2, "releaseDate": day}
               for s, day in (("new", new), ("past", past), ("scored", new))]
        models = d.to_models(raw, {"scored|None": {"agentic": 60}})
        # 점수가 나온 뒤에는 새 모델도 기준을 넘어야 한다
        self.assertEqual([m.name for m in d.select(models, min_agentic=70)], ["new"])
        for key in ("min_terminal", "min_3d", "min_no_halluc"):
            with self.subTest(key=key):
                self.assertEqual([m.name for m in d.select(models, **{key: 40})], ["new", "scored"])

    def test_models_two_versions_behind_their_brand_are_old(self):
        names = ["GPT-6.3 Astra (max)", "GPT-6.2 Sol (low)", "GPT-6.1 Terra (max)", "GPT-6 Luna (low)", "gpt-oss-120b (high)",
                 "DeepSeek V4.1 Flash 1017 (max)", "DeepSeek V4 Pro 0813 (max)", "Qwen4 35B A3B (high)", "Qwen3.8-Flash-Next",
                 "LFM3-1.7B", "X 5.10", "X 5.9", "X 5.2", "Inkling (high)"]
        models = d.to_models([{"slug": str(i), "shortName": n, "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.2}
                              for i, n in enumerate(names)])
        self.assertEqual([m.name for m in models if m.old], ["GPT-6.1 Terra (max)", "GPT-6 Luna (low)", "X 5.2"])
        self.assertEqual(len(d.select(models, released="latest")), len(names) - 3)

    def test_opus_is_not_pushed_out_by_other_claude_tiers(self):
        names = ["Claude Fable 5.7", "Claude Sonnet 5.6", "Claude Haiku 5.5", "Claude Opus 5.5 (max)"]
        models = d.to_models([{"slug": n, "shortName": n, "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.2} for n in names])
        self.assertEqual([m.name for m in models if m.old], ["Claude Haiku 5.5"])
        # Opus도 자기 새 버전이 두 번 나오면 구형으로 빠진다
        models = d.to_models([{"slug": n, "shortName": n, "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.2}
                              for n in ("Claude Opus 5.5 (max)", "Claude Opus 5.6", "Claude Opus 6")])
        self.assertEqual([m.name for m in models if m.old], ["Claude Opus 5.5 (max)"])

    def test_previous_generation_is_shown_only_on_request(self):
        rows = [("Claude Opus 5.6 (high)", "2026-12-21", None), ("Claude Opus 5.5 (high)", "2026-09-22", "2026-12-22"), ("Claude Opus 5 (high)", "2026-07-01", "2026-09-23"),
                ("Claude Sonnet 5.6 (high)", "2026-12-21", None), ("Claude Sonnet 5.5 (high)", "2026-12-01", "2026-12-22"),
                ("Claude Fable 5.2 (high)", "2026-11-09", None), ("Claude Haiku 5.5 (high)", "2026-10-07", None), ("Claude Haiku 4.5 (high)", "2026-01-01", "2026-10-08")]
        models = d.to_models([{"slug": n, "shortName": n, "releaseDate": day, "archived": gone, "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.2}
                              for n, day, gone in rows])
        # 내려간 Sonnet 5.5가 더 새것이어도 Fable 5.2를 밀어내지 않고, 숨은 라인(Haiku)은 직전 세대도 숨긴다
        latest = {"Claude Opus 5.6 (high)", "Claude Sonnet 5.6 (high)", "Claude Fable 5.2 (high)"}
        self.assertEqual({m.name for m in d.select(models, released="latest")}, latest)
        self.assertEqual({m.name for m in d.select(models, released="prev")}, latest | {"Claude Opus 5.5 (high)", "Claude Sonnet 5.5 (high)"})

    def test_history_keeps_last_values_of_models_that_leave_the_leaderboard(self):
        old, new = ({"id": i, "release": {"slug": s}, "intelligenceIndex": v} for i, s, v in (("1", "m-1", 45), ("2", "m-2", 55)))
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, "HISTORY_FILE", d.Path(tmp) / "history.jsonl"):
            self.assertEqual(d.update_history([old], [old]), [])
            self.assertFalse(d.HISTORY_FILE.exists())  # 내려간 모델이 없으면 파일을 건드리지 않는다
            gone = d.update_history([new], [old])
            self.assertEqual([(m["id"], m["intelligenceIndex"]) for m in gone], [("1", 45)])
            self.assertRegex(gone[0]["archived"], r"^\d{4}-\d\d-\d\d$")
            self.assertEqual(d.update_history([new], [new]), gone)  # 다음 실행에도 남는다
            self.assertEqual(d.update_history([old, new], [new]), [])  # 다시 올라오면 현재 값을 쓴다

    def test_one_broken_history_line_does_not_lose_the_others(self):
        old = [{"id": i, "slug": i, "intelligenceIndex": 40} for i in ("a", "b")]
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, "HISTORY_FILE", d.Path(tmp) / "history.jsonl"):
            d.HISTORY_FILE.write_text("\n".join(map(d.json.dumps, old)) + '\n{"id": "c", "sl', encoding="utf-8")
            d.update_history([], [{"id": "d", "slug": "d", "intelligenceIndex": 40}])
            self.assertEqual([m["id"] for m in d.load_history()], ["a", "b", "d"])

    def test_unreachable_sources_fall_back_to_the_last_collected_values(self):
        model = {"id": "x", "slug": "x-1", "shortName": "X 1", "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.2}
        cache = {"fetched_at": "2026-12-01T00:00:00+00:00", "models": [model | {"releaseDate": "2026-11-01"}],
                 "livebench": {"x-1|None": {"agentic": 70}}, "livebench_date": "2026-11-30", "designarena_3d": {"x-1|None": 1400}}

        def fetch(url=d.URL):
            if url == d.URL and not all_down:
                return "page"
            raise OSError("down")

        self.addCleanup(d.source_warnings.clear)
        with (tempfile.TemporaryDirectory() as tmp, patch.object(d, "CACHE_DIR", d.Path(tmp)),
              patch.object(d, "CACHE_FILE", d.Path(tmp) / "models.json"), patch.object(d, "HISTORY_FILE", d.Path(tmp) / "history.jsonl"),
              patch.object(d, "fetch", fetch), patch.object(d, "parse", lambda _: [dict(model)])):
            for all_down, warned in ((False, 2), (True, 1)):
                with self.subTest(all_down=all_down):
                    d.CACHE_FILE.write_text(d.json.dumps(cache), encoding="utf-8")
                    models, fetched_at, lb_date = d.load(refresh=True)
                    self.assertEqual([(m.agentic, m.threed, m.released) for m in models], [(70, 1400, "2026-11-01")])
                    self.assertEqual(lb_date, "2026-11-30")
                    self.assertEqual(fetched_at.isoformat() == cache["fetched_at"], all_down)
                    self.assertEqual(len(d.source_warnings), warned)
                    self.assertEqual(d.json.loads(d.CACHE_FILE.read_text(encoding="utf-8"))["livebench"], cache["livebench"])
            d.CACHE_FILE.unlink()
            with self.assertRaises(OSError):  # 저장된 값도 없으면 실패를 알린다
                d.load(refresh=True)

    def test_release_dates_are_joined_and_filtered_by_age(self):
        recent, past = ((datetime.now(UTC).date() - timedelta(days=n)).isoformat() for n in (179, 181))
        html = "".join(f'{{"slug":"{s}","name":"{s}","deprecated":false,"releaseDate":"{day}"}}' for s, day in (("a", recent), ("b", past)))
        html += "".join(f'{{"id":"00000000-0000-0000-0000-00000000000{i}","release":{{"slug":"{s}","name":"{s}"}},'
                        f'"shortName":"{s}","intelligenceIndex":45,"intelligenceIndexCostPerTask":0.2}}' for i, s in enumerate("abc"))
        models = d.to_models(d.parse(html))
        self.assertEqual([m.released for m in models], [recent, past, None])
        # 날짜를 모르는 모델은 말없이 숨기지 않는다
        self.assertEqual([m.name for m in d.select(models, released="6")], ["a", "c"])
        self.assertEqual(len(d.select(models, released="12")), 3)

    def test_invalid_required_metrics_are_excluded_and_numeric_strings_work(self):
        base = {"slug": "model", "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.2}
        for key in ["intelligenceIndex", "intelligenceIndexCostPerTask"]:
            for value in [None, "$undefined", "NaN", "Infinity", math.nan, math.inf, True, 10**1000]:
                with self.subTest(key=key, value=value):
                    self.assertEqual(d.to_models([dict(base, **{key: value})]), [])
        for cost in [0, -1]:
            self.assertEqual(d.to_models([dict(base, intelligenceIndexCostPerTask=cost)]), [])
        model = d.to_models([dict(base, intelligenceIndex="45.2", intelligenceIndexCostPerTask="0.3", medianEndToEndResponseTimeSeconds="15.9")])[0]
        self.assertEqual(d.cells(model)["time"], "16s")
        self.assertEqual(model.score, 45.2)

    def test_release_shaped_models_are_parsed_per_effort(self):
        # 2026-11 페이지: slug가 release 안으로 들어가고 effort별 객체는 id로 구분, 지표 키 이름도 바뀜
        html = (
            r'{\"id\":\"00000000-0000-0000-0000-000000000001\",\"release\":{\"slug\":\"m\",\"name\":\"M\"},'
            r'\"shortName\":\"M (low)\",\"intelligenceIndex\":40,\"intelligenceIndexCostPerTask\":0.1,'
            r'\"intelligenceIndexTimePerTask\":120.5,\"outputSpeed\":90,\"timeToFirstToken\":3,\"scores\":{\"terminalbench-4-0\":0.5}}'
            r'{\"id\":\"00000000-0000-0000-0000-000000000002\",\"release\":{\"slug\":\"m\",\"name\":\"M\"},'
            r'\"shortName\":\"M (high)\",\"intelligenceIndex\":50,\"intelligenceIndexCostPerTask\":0.3}'
        )
        models = d.to_models(d.parse(html))
        self.assertEqual([model.name for model in models], ["M (low)", "M (high)"])
        low = models[0]
        self.assertEqual((low.time, low.tps, low.ttft, low.tb), (120.5, 90, 3, 0.5))

    def test_lb_shared_marks_effort_fallback_scores(self):
        raw = [
            {"slug": "a", "shortName": "Model A (low)", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2},
            {"slug": "a2", "shortName": "Model A (high)", "intelligenceIndex": 55, "intelligenceIndexCostPerTask": 0.5},
            {"slug": "b", "shortName": "Model B", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2},
        ]
        lb = {"model-a|None": {"agentic": 80.0, "coding": 70.0}, "model-a|high": {"agentic": 85.0, "coding": 75.0},
              "model-b|None": {"agentic": 60.0, "coding": 50.0}}
        models = d.to_models(raw, lb)
        self.assertEqual([(m.agentic, m.lb_shared) for m in models], [(80.0, True), (85.0, False), (60.0, False)])

    def test_shared_agentic_score_names_the_effort_it_was_measured_at(self):
        raw = [{"slug": e, "shortName": f"Model A ({e})", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2} for e in ("high", "max")]
        models = d.to_models(raw, {"model-a|None": {"agentic": 80.0, "effort": "max"}})
        self.assertEqual([(m.agentic, m.lb_shared, m.lb_effort) for m in models], [(80.0, True, "max"), (80.0, False, "max")])

    def test_frontiercode_uses_one_version_and_filters(self):
        raw = [{"slug": s, "shortName": s, "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2, "scores": scores}
               for s, scores in (("a", {"frontiercode-2-0": 0.53}), ("b", {"frontiercode-2-0": 0.31}), ("c", {"frontiercode": 0.6}))]
        models = d.to_models(raw)
        self.assertEqual([m.fcode for m in models], [0.53, 0.31, None])
        self.assertEqual([m.name for m in d.select(models, min_fcode=40)], ["a"])

    def test_automationbench_is_read_per_effort(self):
        raw = [{"slug": e, "shortName": f"A ({e})", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2,
                "scores": {"automationbench-aa": v}} for e, v in (("low", 0.794), ("max", 0.918))]
        self.assertEqual([d.cells(m)["autobench"] for m in d.to_models(raw)], ["79.4", "91.8"])

    def test_release_date_keeps_newer_lower_numbered_line_in_latest(self):
        raw = [
            {"slug": "a", "shortName": "Claude Sonnet 5.5", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2, "releaseDate": "2026-09-22"},
            {"slug": "b", "shortName": "Claude Fable 5.2", "intelligenceIndex": 60, "intelligenceIndexCostPerTask": 0.2, "releaseDate": "2026-11-09"},
            {"slug": "c", "shortName": "Claude 5.6", "intelligenceIndex": 62, "intelligenceIndexCostPerTask": 0.2, "releaseDate": "2026-12-01"},
        ]
        models = d.to_models(raw)
        self.assertEqual([m.name for m in models if m.old], ["Claude Sonnet 5.5"])

    def test_canonical_livebench_fallback_matches_minor_name_differences_without_collisions(self):
        raw = [
            {"slug": "ml4", "shortName": "Mistral Large 4 (high)", "modelCreatorName": "Mistral", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2},
            {"slug": "mw", "shortName": "Muse Wonder (max)", "modelCreatorName": "Meta", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2},
            {"slug": "ae", "shortName": "Amazon Ergo", "modelCreatorName": "Amazon", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2},
            {"slug": "nv", "shortName": "Nemotron 3.5 Super VL", "modelCreatorName": "NVIDIA", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2},
            {"slug": "amb", "shortName": "Alpha 2", "modelCreatorName": "Acme", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 0.2},
        ]
        lb = {
            "mistral-large-4-0|None": {"agentic": 55.0, "coding": 60.0},
            "muse-wonder-1-0|None": {"agentic": 61.0, "coding": 62.0},
            "ergo-1-0|None": {"agentic": 48.0, "coding": 52.0},
            "nemotron-super-vl-3-5|None": {"agentic": 44.0, "coding": 50.0},
            # Two entries that collapse to the same canonical key must NOT match ambiguously
            "alpha-2-0|None": {"agentic": 70.0, "coding": 70.0},
            "2-alpha|None": {"agentic": 80.0, "coding": 80.0},
        }
        models = d.to_models(raw, lb)
        got = {m.name: (m.agentic, m.lb_shared) for m in models}
        self.assertEqual(got["Mistral Large 4 (high)"], (55.0, True))
        self.assertEqual(got["Muse Wonder (max)"], (61.0, True))
        self.assertEqual(got["Amazon Ergo"], (48.0, False))
        self.assertEqual(got["Nemotron 3.5 Super VL"], (44.0, False))
        self.assertEqual(got["Alpha 2"], (None, False))

    def test_fetch_livebench_skips_non_numeric_task_cells(self):
        index = '<script src="/static/js/main.abcdef01.js"></script>'
        bundle = 'const releases = ["20261216"];const info={"Model X":{displayName:"Model X",organization:"X",effort:"max",reasoner:!0},"Model Y":{displayName:"Model Y"}}'
        table = "model,task_a,task_b,code_a\nModel X,80.0,N/A,70.5\nModel Y,N/A,N/A,60.0\n"
        categories = '{"Long Agentic": ["task_a", "task_b"], "Coding": ["code_a"]}'

        def fake_fetch(url: str) -> str:
            if url.endswith("/"):
                return index
            if "main.abcdef01.js" in url:
                return bundle
            if url.endswith("table.csv"):
                return table
            if url.endswith("categories.json"):
                return categories
            raise OSError(f"unexpected {url}")

        with patch.object(d, "fetch", side_effect=fake_fetch):
            scores, date = d.fetch_livebench()
        self.assertEqual(date, "2026-12-16")
        self.assertEqual(scores["model-x|None"], {"agentic": 80.0, "effort": "max"})
        self.assertEqual(scores["model-y|None"], {"agentic": None})

    def test_parse_designarena_and_3d_filter_and_shared_matching(self):
        html = (
            r'{\"category\":\"3d\",\"data\":['
            r'{\"modelId\":\"gpt-6.3-astra-max\",\"elo\":1581},'
            r'{\"modelId\":\"claude-fable-5-2\",\"elo\":1486},'
            r'{\"modelId\":\"claude-fable-5-2-thinking\",\"elo\":1400}'
            r']}'
        )
        da = d.parse_designarena(html)
        self.assertEqual(da["gpt-6-3-astra|max"], 1581.0)
        self.assertEqual(da["claude-fable-5-2|None"], 1486.0)

        raw = [
            {"slug": "a", "shortName": "GPT-6.3 Astra (max)", "intelligenceIndex": 60, "intelligenceIndexCostPerTask": 1.0},
            {"slug": "b", "shortName": "Claude Fable 5.2 (medium)", "intelligenceIndex": 50, "intelligenceIndexCostPerTask": 2.0},
            {"slug": "c", "shortName": "Other Model", "intelligenceIndex": 45, "intelligenceIndexCostPerTask": 0.5},
        ]
        models = d.to_models(raw, designarena=da)
        self.assertEqual([(m.threed, m.threed_shared) for m in models], [(1581.0, False), (1486.0, True), (None, False)])
        self.assertEqual([m.name for m in d.select(models, min_3d=1400)], ["GPT-6.3 Astra (max)", "Claude Fable 5.2 (medium)"])
        self.assertEqual([m.name for m in d.select(models, min_3d=1500)], ["GPT-6.3 Astra (max)"])
        self.assertEqual(d.cells(models[0])["threed"], "1581")

    def test_no_halluc_parsed_and_filtered(self):
        raw = [
            {"slug": "a", "shortName": "Gemini 4", "intelligenceIndex": 55, "intelligenceIndexCostPerTask": 1.0,
             "scores": {"omniscience-non-hallucination": 0.86}},
            {"slug": "b", "shortName": "Other", "intelligenceIndex": 55, "intelligenceIndexCostPerTask": 1.0,
             "scores": {"omniscience-non-hallucination": 0.42}},
            {"slug": "c", "shortName": "Missing", "intelligenceIndex": 55, "intelligenceIndexCostPerTask": 1.0},
        ]
        models = d.to_models(raw)
        self.assertEqual([m.no_halluc for m in models], [0.86, 0.42, None])
        self.assertEqual([m.name for m in d.select(models, min_no_halluc=70)], ["Gemini 4"])
        self.assertEqual(d.cells(models[0])["no_halluc"], "86")


if __name__ == "__main__":
    unittest.main()
