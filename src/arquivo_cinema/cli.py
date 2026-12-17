import argparse
import json
import sys

from .core import analyze, chart_svg, demo_films
from .server import serve

TITLES = {"en": "ARA 1342 — Classic Cinema Archive (demo, reference year 2026)",
          "pt": "ARA 1342 — Arquivo de Cinema Clássico (demo, ano de referência 2026)",
          "es": "ARA 1342 — Archivo de Cine Clásico (demo, año de referencia 2026)"}


def show(summary, lang="en"):
    print(TITLES.get(lang, TITLES["en"]))
    for f in summary["films"]:
        print(f"- {f['title']:<24} {str(f['year']):>4}  {str(f['format']):<14} "
              f"{str(f['condition']):<10} risk {f['risk']:>3} ({f['risk_level']})  "
              f"complete {f['completeness_pct']:>3}%")
        for e in f["errors"]:
            print(f"    error: {e}")
        for w in f["warnings"]:
            print(f"    warning: {w}")
    print(f"{summary['count']} films · valid {summary['valid']} · "
          f"avg completeness {summary['avg_completeness_pct']}% · "
          f"avg risk {summary['avg_risk']} · digitized {summary['digitized_pct']}% · "
          f"{summary['total_runtime_min']} min · {summary['total_reels']} reels · "
          f"{summary['oldest_year']}–{summary['newest_year']}")
    for r in summary["recommendations"]:
        print(f"  -> {r['code']} ({r['count']}): {', '.join(r['titles'])}")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("--version", "version"):
        print("ara1342 1.0.0")
        return 0
    ap = argparse.ArgumentParser(prog="ara1342")
    ap.add_argument("cmd", nargs="?", default="demo",
                    choices=["demo", "arquivo", "grafico", "serve"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--lang", default="en", choices=["en", "pt", "es"])
    a = ap.parse_args(argv)
    if a.cmd == "demo":
        show(analyze(demo_films()), a.lang)
        return 0
    if a.cmd == "arquivo":
        if not a.arg:
            print("usage: ara1342 arquivo exemplo/filmes.json", file=sys.stderr)
            return 2
        with open(a.arg, encoding="utf-8") as fh:
            data = json.load(fh)
        show(analyze(data["films"]), a.lang)
        return 0
    if a.cmd == "grafico":
        out = a.arg or "assets/grafico.svg"
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(chart_svg(demo_films()))
        print("wrote", out)
        return 0
    if a.cmd == "serve":
        serve()
        return 0
    return 2
