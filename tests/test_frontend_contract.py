import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class FrontendContractTests(unittest.TestCase):
    def test_page_is_us_only_with_free_paid_switch(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("UNITED STATES · iOS GAMES", html)
        self.assertIn("APP STORE INTELLIGENCE", html)
        self.assertIn("hero-mark", html)
        self.assertIn("美区 App Store", html)
        self.assertIn("游戏排行榜", html)
        self.assertIn("hero-title-platform", html)
        self.assertIn("hero-title-cn", html)
        self.assertNotIn('class="boards"', html)
        self.assertNotIn('data-board="cn-ios"', html)
        self.assertIn('data-chart="free"', html)
        self.assertIn('data-chart="paid"', html)
        self.assertNotIn("Google Play", html)
        self.assertNotIn("us-android", html)
        self.assertNotIn("中国大陆", html)

    def test_analytics_controls_and_transparency_are_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for feature in (
            'id="exportCsv"',
            'id="refreshData"',
            "历史排名趋势",
            "SHA-256",
            "PastCharts 月度 CSV 归档",
            "来源说明",
            "AppWinners 历史归档入口",
            "function sourceProviderLabel(snap)",
            "项目提供的历史排名清单",
            "非日期专属核验页",
            "/charts/ios/us/free/games/archive",
            "/charts/ios/us/paid/all/archive",
            "授权说明：仅人工核验单页，不批量复制完整榜单。",
            "daydot",
        ):
            self.assertIn(feature, html)

    def test_source_provenance_is_rendered_before_dependent_panels(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        start = html.index("function render(){")
        end = html.index("function setAppView", start)
        render = html[start:end]
        self.assertLess(render.index("renderSource(snap)"), render.index("renderMarketIntelligence(snap)"))
        self.assertIn('src?.source_type==="manual_single_page_entry"', html)
        self.assertIn('id="sourceInfo"', html)

    def test_top_10_scope_is_consistent(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        collector = (ROOT / "scripts" / "collect.py").read_text(encoding="utf-8")
        self.assertIn(".slice(0,10)", html)
        self.assertIn("limit={CHART_LIMIT}/genre={GENRE_ID}", collector)
        self.assertIn("if len(apps) != CHART_LIMIT:", collector)
        self.assertIn('id="dateStrip"', html)
        self.assertIn(".slice(0,10)", html)
        self.assertIn('sourceType==="manual_single_page_entry"', html)
        self.assertIn("function sevenDayCoverage(board)", html)
        self.assertIn("新进 Top 10", html)
        self.assertIn("const selected=S.selected;S.chart=b.dataset.chart", html)
        self.assertNotIn('id="more"', html)

    def test_history_remains_visible_when_latest_file_is_unavailable(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('fetch(cfg.latest,{cache:"no-cache"}).catch(()=>null)', html)
        self.assertIn('fetch(cfg.history,{cache:"no-cache"}).catch(()=>null)', html)
        self.assertIn('if(!ordered.length)throw new Error("latest and history are unavailable or empty")', html)
        self.assertIn('latest:latest||ordered.at(-1)', html)


    def test_ranking_is_primary_and_observations_are_grouped_after_it(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        ranking = html.index('id="listTitle"')
        spotlight = html.index('id="spotlights"')
        source = html.index('id="sourceInfo"')
        radar = html.index('id="marketRadar"')
        self.assertLess(ranking, source)
        self.assertLess(source, radar)
        self.assertLess(ranking, spotlight)
        self.assertNotIn("当日榜单变化", html)
        self.assertNotIn("历史数据质量", html)
        self.assertNotIn('id="insights"', html)
        self.assertNotIn('id="historyAnalysis"', html)

    def test_daily_spotlight_uses_real_rank_comparisons(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for feature in (
            'id="highlightSubtitle"',
            "function renderHighlights(snap)",
            "排名上升",
            "排名回落",
            "新进 Top 10",
            "排名持平",
            "spotlight-full-row",
            "prev.games.find(x=>x.id===game.id)",
            "old.rank-game.rank",
            "priorCalendarDay(snap)",
        ):
            self.assertIn(feature, html)

    def test_lifecycle_surge_and_seven_day_analytics_are_data_derived(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for feature in (
            'id="advancedAnalytics"',
            'id="lifecycleList"',
            'id="surgeList"',
            'id="trendGame"',
            'id="sevenDayChart"',
            "function lifecycleStats(game,snap)",
            "function sevenDayPoints(game,snap)",
            "function renderAdvancedAnalytics(snap)",
            "连续在榜天数",
            "历史最佳",
            "无快照",
            "未进 Top 10",
            "renderAdvancedAnalytics(snap)",
            '$("#trendGame").onchange=()=>renderAdvancedAnalytics(chosen())',
        ):
            self.assertIn(feature, html)
        self.assertIn('const day=byDate.get(date);', html)
        self.assertIn('if(!day)return {date,rank:null,state:"无快照"};', html)
        self.assertIn(':{date,rank:null,state:"未进 Top 10"}', html)
        self.assertNotIn('rank:11', html)
        self.assertIn('x.kind==="change"&&x.value>0', html)

    def test_compact_header_metrics_and_swipeable_date_strip(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertNotIn('<header class="top">', html)
        self.assertNotIn('class="boards"', html)
        self.assertNotIn('id="metrics"', html)
        self.assertIn('id="dateStrip"', html)
        self.assertIn('id="topPodium"', html)
        self.assertIn("function renderPodium(snap)", html)
        self.assertIn('class="date-chip ', html)
        self.assertIn('overflow-x:auto', html)
        self.assertIn('scroll-snap-type:x proximity', html)
        self.assertIn('$("#dateStrip").onclick=', html)
        self.assertNotIn('id="date"', html)

    def test_rank_movement_is_compact_and_flat_is_silent(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("m.kind===\"change\"&&m.value>0?", html)
        self.assertIn("m.kind===\"change\"&&m.value<0?", html)
        self.assertIn("m.value+'</small>'", html)
        self.assertIn("Math.abs(m.value)+'</small>'", html)
        self.assertNotIn('— 持平', html)
        self.assertNotIn(' 前日缺档</small>', html)


    def test_scheme_a_uses_white_canvas_and_violet_hero(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Scheme A — bright white canvas", html)
        self.assertIn("background:linear-gradient(115deg,#fff 0%,#fdfcff 58%,#f4f1ff 100%)", html)
        self.assertIn(".hero-title-platform{color:#7669bd}", html)
        self.assertIn(".hero-title-cn{color:#51449f;text-shadow:none}", html)
        self.assertIn("background:#f3f0ff;color:#5549a8", html)

    def test_page_javascript_parses(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js is not installed")
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        scripts = re.findall(r"<script>(.*?)</script>", html, flags=re.S)
        self.assertTrue(scripts)
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as source:
            source.write("\n".join(scripts))
            source.flush()
            result = subprocess.run([node, "--check", source.name], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


    def test_market_intelligence_modules_are_integrated_and_data_derived(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        js = (ROOT / "scripts" / "market-intelligence.js").read_text(encoding="utf-8")
        for feature in (
            'id="marketRadar"', 'id="competitorCompare"', 'id="marketOpportunity"',
            'id="radarList"', 'id="competitorA"', 'id="competitorB"',
            'id="opportunityList"', 'renderMarketIntelligence(snap)',
            'scripts/market-intelligence.js',
        ):
            self.assertIn(feature, html)
        for feature in (
            "function miRadar(snap)", "function miCompare(snap)",
            "function miOpportunity(snap)", "function miCatalog()",
            "function miDateRange(end,count=7)", "priorCalendarDay(snap)",
            "data-mi-compare", "miRows(date,chart)",
            "没有该榜单快照或游戏未进入 Top 10",
            "mi-rank-track", "mi-opportunity-bars", "越靠上，排名越高",
        ):
            self.assertIn(feature, js)
        self.assertNotIn("fetch(", js, "Market intelligence must not add a third-party data fetch")
        self.assertNotIn("revenue", js.lower())
        self.assertNotIn("market share", js.lower())
        self.assertIn("normalizeFor(raw,chart)", js, "Competitor choices must stay within the selected chart")
        self.assertIn("normalizeFor(raw,S.chart)", js, "Historical best rank must use the selected chart")
        self.assertIn("observed.length>=2", js, "A single snapshot must not be presented as a change comparison")
        self.assertIn("暂不可比", js)
        node = shutil.which("node")
        if node:
            result = subprocess.run([node, "--check", str(ROOT / "scripts" / "market-intelligence.js")],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
