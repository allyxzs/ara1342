import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from arquivo_cinema.core import (analyze, chart_svg, completeness, demo_films,
                                 find_duplicates, preservation_risk, risk_level,
                                 validate_film)
from arquivo_cinema.web import PAGE

ROOT = os.path.join(os.path.dirname(__file__), "..")


class TestArchive(unittest.TestCase):
    def test_demo_summary(self):
        s = analyze(demo_films())
        self.assertEqual(s["count"], 8)
        self.assertEqual(s["valid"], 7)
        self.assertEqual(s["avg_completeness_pct"], 95.0)
        self.assertEqual(s["avg_risk"], 47.0)
        self.assertEqual(s["digitized_pct"], 50.0)
        self.assertEqual(s["total_runtime_min"], 731)
        self.assertEqual(s["total_reels"], 46)
        self.assertEqual((s["oldest_year"], s["newest_year"]), (1927, 1971))
        self.assertEqual(s["films"][0]["title"], "A Lua de Prata")  # highest risk first
        self.assertEqual(s["films"][0]["risk"], 100)
        self.assertEqual(s["by_risk_level"],
                         {"critical": 1, "high": 3, "low": 3, "moderate": 1})

    def test_validation(self):
        errors, warnings = validate_film({"title": "", "year": 1700, "format": "vhs",
                                          "condition": "shiny", "checksum": "abc"})
        self.assertEqual(len(errors), 5)
        errors, warnings = validate_film(demo_films()[0])  # nitrate, warm, no checksum
        self.assertEqual(errors, [])
        self.assertTrue(any("nitrate" in w for w in warnings))
        self.assertTrue(any("warm" in w for w in warnings))
        self.assertEqual(validate_film("nope")[0], ["record is not an object"])
        self.assertEqual(validate_film(demo_films()[5]), ([], []))

    def test_completeness_and_risk(self):
        self.assertEqual(completeness(demo_films()[5]), 100)
        self.assertEqual(completeness({}), 0)
        self.assertEqual(completeness({"title": "X", "year": 1950}), 20)
        good = dict(demo_films()[5])
        worse = dict(good, condition="critical", digitized=False, checksum=None,
                     storage_temp_c=24, humidity_pct=70)
        self.assertLess(preservation_risk(good), preservation_risk(worse))
        self.assertEqual(risk_level(90), "critical")
        self.assertEqual(risk_level(50), "high")
        self.assertEqual(risk_level(28), "moderate")
        self.assertEqual(risk_level(3), "low")

    def test_duplicates_and_recommendations(self):
        dups = find_duplicates(demo_films())
        self.assertEqual(len(dups), 1)
        self.assertEqual((dups[0]["title"], dups[0]["year"], dups[0]["count"]),
                         ("Maré Baixa", 1948, 2))
        # accent/case-insensitive matching
        self.assertEqual(len(find_duplicates(
            [{"title": "Maré Baixa", "year": 1948},
             {"title": "MARE BAIXA", "year": 1948}])), 1)
        codes = [r["code"] for r in analyze(demo_films())["recommendations"]]
        self.assertEqual(codes, ["digitize_urgently", "isolate_nitrate", "add_checksums",
                                 "fix_errors", "review_duplicates", "control_climate"])

    def test_errors(self):
        with self.assertRaises(ValueError):
            analyze([])
        with self.assertRaises(ValueError):
            analyze("films")

    def test_chart_deterministic(self):
        svg = chart_svg(demo_films())
        self.assertEqual(svg, chart_svg(demo_films()))
        self.assertIn("A Lua de Prata", svg)
        self.assertIn("avg risk 47.0", svg)

    def test_trilingual_page(self):
        for needle in ["en:{", "pt:{", "es:{", "localStorage", "ara1342-lang",
                       'data-lang="en"', 'data-lang="pt"', 'data-lang="es"',
                       'document.documentElement.lang']:
            self.assertIn(needle, PAGE)
        # every i18n key exists exactly once per language (3 total)
        starts = [(lang, PAGE.index(f"\n{lang}:{{")) for lang in ("en", "pt", "es")]
        segments = [PAGE[starts[i][1]:starts[i + 1][1] if i < 2 else PAGE.index("}};")]
                    for i in range(3)]
        key_sets = [set(re.findall(r"(\w+):\"", body)) for body in segments]
        self.assertEqual(key_sets[0], key_sets[1])
        self.assertEqual(key_sets[0], key_sets[2])
        self.assertGreaterEqual(len(key_sets[0]), 20)

    def test_readmes(self):
        for f in ["README.md", "README.pt-BR.md", "README.es.md"]:
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                txt = fh.read()
            for link in ["README.md", "README.pt-BR.md", "README.es.md",
                         "assets/demo.gif", "assets/print.png", "assets/grafico.svg",
                         "assets/logo.svg", "127.0.0.1:13420", "/api/arquivo"]:
                self.assertIn(link, txt, f"{f} missing {link}")

    def test_example_file(self):
        with open(os.path.join(ROOT, "exemplo/filmes.json"), encoding="utf-8") as fh:
            s = analyze(json.load(fh)["films"])
        self.assertEqual(s["count"], 8)
        self.assertEqual(s["avg_risk"], 47.0)


if __name__ == "__main__":
    unittest.main()
