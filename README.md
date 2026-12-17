# ARA 1342 · Classic Cinema Archive

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![ARA 1342 demo](assets/demo.gif)

<img src="assets/logo.svg" alt="ARA 1342 logo — a silver film can" width="96">

> **Every reel accounted for, every risk on the shelf where you can see it.**

ARA 1342 · Arquivo de Cinema Clássico — preserva registros e metadados de cinema clássico (família ARA 13xx)

A local, private archive agent for classic-cinema collections. It validates
film records (title, year, format, condition, metadata and SHA-256 checksum),
scores metadata completeness and preservation risk for every print, finds
likely duplicates, and summarises the collection with concrete care
recommendations — digitize urgently, isolate nitrate, add checksums, complete
metadata, fix invalid records, review duplicates, control storage climate.
Everything runs on your machine: Python standard library only, zero
dependencies, no cloud, no telemetry.

## What it does

- **Validation** — errors for missing titles, impossible years (before 1888
  or after the 2026 reference year), unknown formats/conditions, bad runtimes
  or reel counts, and checksums that are not SHA-256 hex digests; warnings for
  missing metadata, undigitized nitrate, and warm/humid storage.
- **Completeness** — percentage of the ten tracked metadata fields present
  (title, year, format, condition, director, country, runtime, reels,
  checksum, location).
- **Preservation risk (0–100)** — condition, nitrate stock, age, storage
  temperature/humidity, missing checksum, not digitized, and metadata gaps,
  banded as low / moderate / high / critical.
- **Duplicates** — prints sharing normalized title + year (accent- and
  case-insensitive).
- **Collection summary** — counts by format, condition, risk level and
  decade, digitized share, total runtime and reels, oldest/newest year, and
  the recommendation list above.

## Example (real demo output)

```text
$ ./bin/ara1342 demo
ARA 1342 — Classic Cinema Archive (demo, reference year 2026)
- A Lua de Prata           1927  nitrate-35mm   critical   risk 100 (critical)  complete  90%
    warning: missing checksum
    warning: nitrate print not digitized
    warning: storage too warm: 21 °C
    warning: storage too humid: 58% RH
- O Trem da Meia-Noite     1934  35mm           poor       risk  71 (high)  complete 100%
...
8 films · valid 7 · avg completeness 95.0% · avg risk 47.0 · digitized 50.0% · 731 min · 46 reels · 1927–1971
  -> digitize_urgently (3): A Lua de Prata, O Trem da Meia-Noite, Maré Baixa
  -> isolate_nitrate (1): A Lua de Prata
  -> review_duplicates (1): Maré Baixa
```

The demo collection is fictional and fixed, so the output is deterministic
and works fully offline.

![ARA 1342 dashboard — silver-blue film cans on a dark shelf](assets/print.png)

![Preservation risk per film](assets/grafico.svg)

## How to run

Requires Python 3.10+. No dependencies to install.

```bash
./bin/ara1342 demo                          # deterministic demo
./bin/ara1342 arquivo exemplo/filmes.json   # analyze your records (JSON)
./bin/ara1342 demo --lang pt                # CLI titles in en | pt | es
./bin/ara1342 grafico assets/grafico.svg    # regenerate the risk chart
./bin/ara1342 serve                         # web UI + API on 127.0.0.1:13420
./bin/ara1342 --version
make test                                   # unit tests
make check                                  # tests + chart diff + demo + example
```

Input JSON: `{"films": [{"title": "…", "year": 1948, "format": "35mm",
"condition": "fair", "director": "…", "country": "PT", "runtime_min": 112,
"reels": 8, "checksum": "<sha256 hex or null>", "digitized": true,
"location": "Vault B-02", "storage_temp_c": 12, "humidity_pct": 38}]}`.
Formats: `nitrate-35mm`, `35mm`, `16mm`, `70mm`, `super-8`, `9.5mm`,
`digital`. Conditions: `excellent`, `good`, `fair`, `poor`, `critical`.

## Web interface and API

`./bin/ara1342 serve` opens a dark premium dashboard in silver blue, with
circular film cans as the hero component — one can per print, its risk score
stamped in the centre. The interface is complete in **English (default),
Portuguese and Spanish**, with a visible EN/PT/ES selector; the choice is
saved in `localStorage` and the document language follows it. You can also
paste your own records JSON and re-run the analysis in the page.

The server listens only on `127.0.0.1:13420`:

| Route | Description |
|---|---|
| `GET /` | Trilingual dashboard |
| `GET /api/health` | `{"ok": true, "agente": "ara1342", "porta": 13420}` |
| `GET /api/demo` | Full analysis of the demo collection |
| `POST /api/arquivo` | Body `{"films": [...]}` → full analysis JSON |

## Tests

```bash
make test    # python3 -m unittest discover -s tests -v
make check   # tests + deterministic chart diff + demo + example file
```

Tests cover the demo summary, validation errors/warnings, completeness and
risk scoring, duplicate detection, recommendations, chart determinism, the
three language dictionaries (equivalent key sets, selector, saved
preference), the three linked READMEs, and the example file.

## Privacy

Local and private by design: no network calls, no CDN, no telemetry, no
accounts. Your collection records never leave the machine; the only socket
is `127.0.0.1:13420`, and only while you run `serve`.

## Honest limits

- Risk is a **triage heuristic** computed from the metadata you provide — not
  a physical inspection, and not a substitute for a film conservator or a
  rated nitrate vault. Nitrate stock is flammable: follow your institution's
  fire-safety rules regardless of any score here.
- Checksums are validated for shape (SHA-256 hex), not recomputed against
  actual files.
- Duplicate detection matches title + year only; different cuts of the same
  film will be flagged for your review, not merged automatically.
- Storage thresholds (18 °C, 50% RH) are simple warning lines, not archival
  standards for every stock type.

## License

MIT — Copyright (c) 2026 allyxzs. See [LICENSE](LICENSE).
