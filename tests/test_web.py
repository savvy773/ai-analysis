"""HTML 리포트 생성, 임베드 스크립트 구문, 스타일 티어 경계값 검증."""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path

from ai_analysis import data as d
from ai_analysis import style as st
from ai_analysis import web


def _sample_model(name: str, creator: str = "OpenAI", score: float = 50.0, cost: float = 1.0,
                  time: float | None = 100.0, tb: float | None = 0.5, agentic: float | None = 70.0,
                  threed: float | None = 1450.0, no_halluc: float | None = 0.80) -> d.Model:
    return d.Model(
        name=name, creator=creator, score=score, cost=cost, time=time, tb=tb,
        tps=100.0, ttft=2.0, price_in=0.1, price_out=0.5, context=1000000,
        agentic=agentic, lb_shared=True, threed=threed, threed_shared=True, no_halluc=no_halluc,
        released="2026-12-01", slug="sample",
    )


class WebBuildTest(unittest.TestCase):
    def test_build_embeds_valid_json_escapes_script_and_includes_effort_classes(self):
        models = [
            _sample_model("GPT-6.3 Astra (high)", "OpenAI", score=57.0, cost=0.005),
            _sample_model("Evil </script> (low)", "Anthropic", score=45.0, cost=0.05),
        ]
        html = web.build(models, datetime(2026, 12, 19, tzinfo=UTC), "2026-12-16", {"maker": "all"})
        self.assertNotIn("Evil </script>", html)
        self.assertNotIn("<!--<script", web.build([_sample_model("x <!--<script> y")], datetime(2026, 12, 19, tzinfo=UTC), None))
        match = re.search(r"const D = (\{.*?\});", html)
        self.assertIsNotNone(match)
        payload = json.loads(match.group(1))
        self.assertEqual(len(payload["models"]), 2)
        self.assertEqual(list(payload["makers"].keys()), ["all", "google", "claude", "openai", "other"])
        self.assertEqual([m["key"] for m in payload["metrics"]], ["cost", "time", "score", "tb", "fcode", "agentic", "autobench", "no_halluc", "threed"])
        self.assertTrue(payload["has3d"])
        self.assertIn('col: "threed", key: "threedMin"', html)
        self.assertIn('col: "no_halluc", key: "noHallucMin"', html)
        self.assertIn('col: "fcode", key: "fcodeMin"', html)
        self.assertEqual([m["key"] for m in payload["metrics"] if m["optional"]], ["autobench"])  # hidden until turned on in Columns
        self.assertIn("measuredAt", html)  # an Agentic score says which effort it was measured at
        self.assertIn("cols-trigger", html)
        self.assertIn("cols-popover", html)
        self.assertIn("hiddenCols", html)
        self.assertIn("colOrder", html)
        self.assertIn("drag-handle", html)
        self.assertIn("GREEN_FLOOR", html)
        self.assertIn("scoreStyle", html)
        self.assertIn("effort-col", html)
        self.assertIn("EFFORT_ORDER", html)
        self.assertIn("col-filter-popover", html)
        self.assertIn("data-filter-col", html)
        self.assertIn("{ ArrowUp: -1, ArrowDown: 1 }", html)
        self.assertIn("modelIdToIndex.get(saved.sel)", html)  # the selected row survives a reload
        self.assertIn('e.target.closest(".sort-button")', html)  # only the column name sorts
        self.assertIn("PRESETS_KEY", html)
        self.assertIn("hidden: [...hiddenModels], mains:", html)  # presets carry hidden and main models
        self.assertIn("BUILTIN_PRESETS", html)
        self.assertNotIn("Coding Focus", html)
        self.assertIn("presets-trigger", html)
        self.assertIn("presets-popover", html)
        self.assertIn("HIDDEN_KEY", html)
        self.assertIn("MAIN_KEY", html)
        self.assertIn("hidden-panel", html)
        self.assertIn("restore-hidden", html)
        self.assertIn("data-hide", html)
        self.assertIn("data-main", html)
        self.assertIn("vs-track", html)
        self.assertIn('id="vs-summary"', html)  # Compare says what the extra cost buys
        self.assertIn('setProperty("--s"', html)  # one green whose strength follows the gap to the best
        self.assertNotIn("links-trigger", html)
        for cls in ("effort-minimal", "effort-low", "effort-medium", "effort-high", "effort-xhigh", "effort-max",
                    "hi-1", "hi-2", "hi-3", "hi-4", "contain: layout style", "min-height: 38px",
                    "min-height: 158px", "min-height: 62px"):
            self.assertIn(cls, html)

        self.assertIn('time: (v) => Math.round(v) + "s"', html)
        self.assertIn("tb: (v) => String(Math.floor(v * 100))", html)
        self.assertNotIn('Math.floor(v * 100) + "%"', html)
        if shutil.which("node"):
            script_match = re.search(r"<script>\n(.*?)\n</script>", html, re.S)
            self.assertIsNotNone(script_match)
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as f:
                f.write(script_match.group(1))
                tmp = Path(f.name)
            try:
                res = subprocess.run(["node", "--check", str(tmp)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, msg=res.stderr)
            finally:
                tmp.unlink(missing_ok=True)


class StyleTiersTest(unittest.TestCase):
    def test_tiers_and_cell_style_for_small_lists_and_none(self):
        m1 = _sample_model("A", score=60.0, cost=0.5, tb=None)
        t1 = st.tiers([m1])
        self.assertEqual(st.cell_style("score", 60.0, t1), (st.BEST, True))
        self.assertEqual(st.cell_style("tb", None, t1), (st.MISSING, False))

        m2 = _sample_model("B", score=40.0, cost=2.0)
        t2 = st.tiers([m1, m2])
        self.assertEqual(st.cell_style("score", 60.0, t2), (st.BEST, True))
        self.assertEqual(st.cell_style("score", 40.0, t2), (st.POOR, False))
        self.assertEqual(st.cell_style("cost", 0.5, t2), (st.BEST, True))
        self.assertEqual(st.cell_style("cost", 2.0, t2), (st.POOR, False))

        m3 = _sample_model("C", score=50.0, cost=1.0)
        t3 = st.tiers([m1, m2, m3])
        self.assertEqual(st.cell_style("score", 50.0, t3), ("", False))

        # Ties at best both receive BEST
        m_tie = _sample_model("D", score=60.0, cost=0.5)
        t_tie = st.tiers([m1, m_tie, m2])
        self.assertEqual(st.cell_style("score", 60.0, t_tie), (st.BEST, True))


if __name__ == "__main__":
    unittest.main()
