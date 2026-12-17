"""ARA 1342 Classic Cinema Archive — preservation core (stdlib only).

Validates film records (title/year/format/condition/metadata/checksum),
scores metadata completeness and preservation risk, finds duplicates and
summarises the collection with actionable recommendations. Offline and
deterministic: the reference year is fixed.
"""
import re
import unicodedata
from collections import Counter

REFERENCE_YEAR = 2026
FORMATS = {"nitrate-35mm", "35mm", "16mm", "70mm", "super-8", "9.5mm", "digital"}
CONDITIONS = {"excellent", "good", "fair", "poor", "critical"}
METADATA_FIELDS = ["title", "year", "format", "condition", "director", "country",
                   "runtime_min", "reels", "checksum", "location"]
_CONDITION_RISK = {"excellent": 2, "good": 12, "fair": 32, "poor": 58, "critical": 85}
_CHECKSUM_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def _norm(text):
    text = unicodedata.normalize("NFKD", str(text or ""))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def validate_film(film):
    """Return (errors, warnings) for one record; never raises on bad data."""
    errors, warnings = [], []
    if not isinstance(film, dict):
        return ["record is not an object"], []
    if not str(film.get("title") or "").strip():
        errors.append("missing title")
    year = film.get("year")
    if year is None:
        warnings.append("missing year")
    elif not isinstance(year, int) or isinstance(year, bool) or not 1888 <= year <= REFERENCE_YEAR:
        errors.append(f"invalid year: {year!r}")
    fmt = film.get("format")
    if fmt is None:
        warnings.append("missing format")
    elif fmt not in FORMATS:
        errors.append(f"unknown format: {fmt!r}")
    cond = film.get("condition")
    if cond is None:
        warnings.append("missing condition")
    elif cond not in CONDITIONS:
        errors.append(f"unknown condition: {cond!r}")
    runtime = film.get("runtime_min")
    if runtime is not None and (not isinstance(runtime, (int, float))
                                or isinstance(runtime, bool) or runtime <= 0):
        errors.append(f"invalid runtime_min: {runtime!r}")
    reels = film.get("reels")
    if reels is not None and (not isinstance(reels, int) or isinstance(reels, bool) or reels < 1):
        errors.append(f"invalid reels: {reels!r}")
    checksum = film.get("checksum")
    if checksum is None:
        warnings.append("missing checksum")
    elif not _CHECKSUM_RE.match(str(checksum)):
        errors.append("checksum is not a SHA-256 hex digest")
    if fmt == "nitrate-35mm" and film.get("digitized") is not True:
        warnings.append("nitrate print not digitized")
    temp, hum = film.get("storage_temp_c"), film.get("humidity_pct")
    if isinstance(temp, (int, float)) and temp > 18:
        warnings.append(f"storage too warm: {temp} °C")
    if isinstance(hum, (int, float)) and hum > 50:
        warnings.append(f"storage too humid: {hum}% RH")
    return errors, warnings


def completeness(film):
    """Percentage (0–100) of the tracked metadata fields that are present."""
    present = sum(1 for f in METADATA_FIELDS
                  if film.get(f) is not None and str(film.get(f)).strip() != "")
    return round(100 * present / len(METADATA_FIELDS))


def preservation_risk(film):
    """Risk score 0–100 from condition, stock, age, storage and safeguards."""
    score = _CONDITION_RISK.get(film.get("condition"), 45)
    if film.get("format") == "nitrate-35mm":
        score += 18
    year = film.get("year")
    if isinstance(year, int) and not isinstance(year, bool):
        score += min(12, max(0, (REFERENCE_YEAR - year)) // 12)
    temp, hum = film.get("storage_temp_c"), film.get("humidity_pct")
    if isinstance(temp, (int, float)) and temp > 18:
        score += min(10, round((temp - 18) * 1.5))
    if isinstance(hum, (int, float)) and hum > 50:
        score += min(10, round((hum - 50) / 3))
    if not film.get("checksum"):
        score += 6
    if film.get("digitized") is not True:
        score += 6
    score += round((100 - completeness(film)) * 0.08)
    return max(0, min(100, score))


def risk_level(score):
    if score >= 75:
        return "critical"
    if score >= 50:
        return "high"
    if score >= 28:
        return "moderate"
    return "low"


def find_duplicates(films):
    """Groups sharing normalized title + year (likely duplicate prints)."""
    groups = {}
    for i, film in enumerate(films):
        key = (_norm(film.get("title")), film.get("year"))
        if key[0]:
            groups.setdefault(key, []).append(i)
    return [{"title": films[idx[0]].get("title"), "year": key[1],
             "indexes": idx, "count": len(idx)}
            for key, idx in sorted(groups.items(), key=lambda kv: kv[1][0])
            if len(idx) > 1]


def analyze(films):
    if not isinstance(films, list) or not films:
        raise ValueError("films must be a non-empty list")
    records = []
    for film in films:
        film = film if isinstance(film, dict) else {}
        errors, warnings = validate_film(film)
        risk = preservation_risk(film)
        records.append({
            "title": film.get("title") or "(untitled)",
            "year": film.get("year"), "format": film.get("format"),
            "condition": film.get("condition"),
            "director": film.get("director"), "country": film.get("country"),
            "runtime_min": film.get("runtime_min"), "reels": film.get("reels"),
            "digitized": film.get("digitized") is True,
            "location": film.get("location"),
            "completeness_pct": completeness(film),
            "risk": risk, "risk_level": risk_level(risk),
            "errors": errors, "warnings": warnings,
            "valid": not errors,
        })
    records.sort(key=lambda r: (-r["risk"], str(r["title"])))
    duplicates = find_duplicates([f if isinstance(f, dict) else {} for f in films])
    years = [r["year"] for r in records if isinstance(r["year"], int)]
    recommendations = []

    def rec(code, titles):
        if titles:
            recommendations.append({"code": code, "count": len(titles), "titles": titles})

    rec("digitize_urgently", [r["title"] for r in records
                              if r["risk_level"] in ("critical", "high") and not r["digitized"]])
    rec("isolate_nitrate", [r["title"] for r in records if r["format"] == "nitrate-35mm"])
    rec("add_checksums", [r["title"] for r in records
                          if any("checksum" in w for w in r["warnings"])])
    rec("complete_metadata", [r["title"] for r in records if r["completeness_pct"] < 80])
    rec("fix_errors", [r["title"] for r in records if r["errors"]])
    rec("review_duplicates", [d["title"] for d in duplicates])
    rec("control_climate", [r["title"] for r in records
                            if any("storage" in w for w in r["warnings"])])
    n = len(records)
    return {
        "reference_year": REFERENCE_YEAR,
        "count": n,
        "valid": sum(1 for r in records if r["valid"]),
        "with_errors": sum(1 for r in records if r["errors"]),
        "avg_completeness_pct": round(sum(r["completeness_pct"] for r in records) / n, 1),
        "avg_risk": round(sum(r["risk"] for r in records) / n, 1),
        "digitized": sum(1 for r in records if r["digitized"]),
        "digitized_pct": round(100 * sum(1 for r in records if r["digitized"]) / n, 1),
        "total_runtime_min": sum(r["runtime_min"] for r in records
                                 if isinstance(r["runtime_min"], (int, float))),
        "total_reels": sum(r["reels"] for r in records if isinstance(r["reels"], int)),
        "oldest_year": min(years) if years else None,
        "newest_year": max(years) if years else None,
        "by_format": dict(sorted(Counter(r["format"] or "unknown" for r in records).items())),
        "by_condition": dict(sorted(Counter(r["condition"] or "unknown" for r in records).items())),
        "by_risk_level": dict(sorted(Counter(r["risk_level"] for r in records).items())),
        "by_decade": dict(sorted(Counter(f"{y // 10 * 10}s" for y in years).items())),
        "duplicates": duplicates,
        "recommendations": recommendations,
        "films": records,
    }


def demo_films():
    """Fixed fictional collection for the offline demo."""
    ck = lambda c: c * 64  # placeholder hex digests, fictional
    return [
        {"title": "A Lua de Prata", "year": 1927, "format": "nitrate-35mm",
         "condition": "critical", "director": "Helena Vasques", "country": "BR",
         "runtime_min": 84, "reels": 6, "checksum": None, "digitized": False,
         "location": "Vault A-01", "storage_temp_c": 21, "humidity_pct": 58},
        {"title": "O Trem da Meia-Noite", "year": 1934, "format": "35mm",
         "condition": "poor", "director": "Otto Lindqvist", "country": "SE",
         "runtime_min": 97, "reels": 7, "checksum": ck("a"), "digitized": False,
         "location": "Vault A-04", "storage_temp_c": 16, "humidity_pct": 44},
        {"title": "Maré Baixa", "year": 1948, "format": "35mm", "condition": "fair",
         "director": "Clara Menezes", "country": "PT", "runtime_min": 112,
         "reels": 8, "checksum": ck("b"), "digitized": True,
         "location": "Vault B-02", "storage_temp_c": 12, "humidity_pct": 38},
        {"title": "Cidade de Vidro", "year": 1955, "format": "16mm",
         "condition": "good", "director": "Rui Tavares", "country": "BR",
         "runtime_min": 76, "reels": 4, "checksum": ck("c"), "digitized": True,
         "location": "Vault B-07", "storage_temp_c": 11, "humidity_pct": 35},
        {"title": "Maré Baixa", "year": 1948, "format": "16mm", "condition": "fair",
         "director": "Clara Menezes", "country": "PT", "runtime_min": 110,
         "reels": 5, "checksum": None, "digitized": False,
         "location": "Vault C-01", "storage_temp_c": 19, "humidity_pct": 52},
        {"title": "O Último Farol", "year": 1962, "format": "70mm",
         "condition": "excellent", "director": "Ingrid Halvorsen", "country": "NO",
         "runtime_min": 141, "reels": 9, "checksum": ck("d"), "digitized": True,
         "location": "Vault D-01", "storage_temp_c": 8, "humidity_pct": 30},
        {"title": "Jardim de Inverno", "year": 1971, "format": "super-8",
         "condition": "good", "director": None, "country": "AR",
         "runtime_min": 23, "reels": 1, "checksum": "not-a-digest",
         "digitized": False, "location": None,
         "storage_temp_c": 17, "humidity_pct": 47},
        {"title": "Noite Sem Lua", "year": 1939, "format": "35mm",
         "condition": "poor", "director": "Emile Fabre", "country": "FR",
         "runtime_min": 88, "reels": 6, "checksum": ck("e"), "digitized": True,
         "location": "Vault A-09", "storage_temp_c": 14, "humidity_pct": 41},
    ]


def chart_svg(films):
    """Deterministic SVG: preservation risk per film, silver-blue cans."""
    summary = analyze(films)
    rows = summary["films"]
    width, row_h, top = 920, 52, 96
    height = top + row_h * len(rows) + 56
    colors = {"critical": "#ff5d73", "high": "#ffb454",
               "moderate": "#57c8ff", "low": "#6ee7c8"}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="#0a101d"/>',
           '<text x="36" y="44" font-family="sans-serif" font-size="26" '
           'font-weight="700" fill="#e8f1ff">ARA 1342 · Classic Cinema Archive</text>',
           '<text x="36" y="70" font-family="sans-serif" font-size="14" '
           'fill="#93a7c4">Preservation risk per film (0–100) · reference year 2026</text>']
    for i, r in enumerate(rows):
        y = top + i * row_h
        color = colors[r["risk_level"]]
        bar_w = round(430 * r["risk"] / 100)
        title = str(r["title"]).replace("&", "&amp;").replace("<", "&lt;")
        out += [
            f'<circle cx="66" cy="{y + 18}" r="17" fill="#16233a" stroke="#c7d6ee" stroke-width="2"/>',
            f'<circle cx="66" cy="{y + 18}" r="5" fill="#0a101d" stroke="#8fb4e8"/>',
            f'<text x="98" y="{y + 14}" font-family="sans-serif" font-size="15" '
            f'fill="#e8f1ff">{title} ({r["year"] or "?"})</text>',
            f'<text x="98" y="{y + 33}" font-family="sans-serif" font-size="12" '
            f'fill="#93a7c4">{r["format"] or "?"} · {r["condition"] or "?"} · '
            f'completeness {r["completeness_pct"]}%</text>',
            f'<rect x="430" y="{y + 6}" width="430" height="18" rx="9" fill="#16233a"/>',
            f'<rect x="430" y="{y + 6}" width="{bar_w}" height="18" rx="9" fill="{color}"/>',
            f'<text x="872" y="{y + 21}" font-family="sans-serif" font-size="16" '
            f'font-weight="700" fill="{color}">{r["risk"]}</text>',
        ]
    out.append(f'<text x="36" y="{height - 20}" font-family="sans-serif" font-size="12" '
               f'fill="#93a7c4">{summary["count"]} films · avg risk {summary["avg_risk"]} · '
               f'avg completeness {summary["avg_completeness_pct"]}% · '
               f'digitized {summary["digitized_pct"]}%</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"
