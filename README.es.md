# ARA 1342 · Archivo de Cine Clásico

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![Demostración de ARA 1342](assets/demo.gif)

<img src="assets/logo.svg" alt="Logotipo de ARA 1342: una lata de película plateada" width="96">

> **Cada rollo contabilizado, cada riesgo visible en el estante.**

ARA 1342 · Arquivo de Cinema Clássico — preserva registros e metadados de cinema clássico (família ARA 13xx)

Un agente de archivo local y privado para colecciones de cine clásico.
Valida registros de películas (título, año, formato, estado, metadatos y suma
SHA-256), calcula la completitud de los metadatos y el riesgo de
preservación de cada copia, encuentra probables duplicados y resume la
colección con recomendaciones concretas de cuidado: digitalizar con
urgencia, aislar el nitrato, añadir sumas de verificación, completar
metadatos, corregir registros inválidos, revisar duplicados y controlar el
clima del depósito. Todo funciona en tu máquina: solo biblioteca estándar de
Python, cero dependencias, sin nube, sin telemetría.

## Qué hace

- **Validación** — errores por título ausente, años imposibles (antes de
  1888 o después del año de referencia 2026), formatos/estados desconocidos,
  duraciones o conteos de rollos inválidos y sumas que no son resúmenes
  SHA-256 en hexadecimal; avisos por metadatos ausentes, nitrato no
  digitalizado y depósito cálido/húmedo.
- **Completitud** — porcentaje de los diez campos de metadatos seguidos que
  están presentes (título, año, formato, estado, dirección, país, duración,
  rollos, suma de verificación, ubicación).
- **Riesgo de preservación (0–100)** — estado, soporte de nitrato, edad,
  temperatura/humedad del depósito, suma ausente, no digitalizada y vacíos
  de metadatos, en bandas bajo / moderado / alto / crítico.
- **Duplicados** — copias con título normalizado + año iguales (sin acentos
  y sin distinguir mayúsculas).
- **Resumen de la colección** — conteos por formato, estado, nivel de riesgo
  y década, porcentaje digitalizado, duración y rollos totales, año más
  antiguo y más reciente, y la lista de recomendaciones anterior.

## Ejemplo (salida real de la demo)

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

La colección de la demo es ficticia y fija, así que la salida es determinista
y funciona totalmente sin conexión.

![Panel de ARA 1342: latas de película plateadas y azules en un estante oscuro](assets/print.png)

![Riesgo de preservación por película](assets/grafico.svg)

## Cómo ejecutarlo

Requiere Python 3.10+. Sin dependencias que instalar.

```bash
./bin/ara1342 demo                          # demo determinista
./bin/ara1342 arquivo exemplo/filmes.json   # analiza tus registros (JSON)
./bin/ara1342 demo --lang es                # títulos de la CLI en en | pt | es
./bin/ara1342 grafico assets/grafico.svg    # regenera el gráfico de riesgo
./bin/ara1342 serve                         # interfaz web + API en 127.0.0.1:13420
./bin/ara1342 --version
make test                                   # pruebas unitarias
make check                                  # pruebas + diff del gráfico + demo + ejemplo
```

JSON de entrada: `{"films": [{"title": "…", "year": 1948, "format": "35mm",
"condition": "fair", "director": "…", "country": "PT", "runtime_min": 112,
"reels": 8, "checksum": "<sha256 hex o null>", "digitized": true,
"location": "Vault B-02", "storage_temp_c": 12, "humidity_pct": 38}]}`.
Formatos: `nitrate-35mm`, `35mm`, `16mm`, `70mm`, `super-8`, `9.5mm`,
`digital`. Estados: `excellent`, `good`, `fair`, `poor`, `critical`.

## Interfaz web y API

`./bin/ara1342 serve` abre un panel oscuro premium en plata azul, con latas
de película circulares como componente héroe: una lata por copia, con el
riesgo estampado en el centro. La interfaz es completa en **inglés (por
defecto), portugués y español**, con selector EN/PT/ES visible; la elección
se guarda en `localStorage` y el idioma del documento la sigue. También
puedes pegar el JSON de tus registros y ejecutar el análisis en la propia
página.

El servidor escucha solo en `127.0.0.1:13420`:

| Ruta | Descripción |
|---|---|
| `GET /` | Panel trilingüe |
| `GET /api/health` | `{"ok": true, "agente": "ara1342", "porta": 13420}` |
| `GET /api/demo` | Análisis completo de la colección de demostración |
| `POST /api/arquivo` | Cuerpo `{"films": [...]}` → JSON del análisis completo |

## Pruebas

```bash
make test    # python3 -m unittest discover -s tests -v
make check   # pruebas + diff del gráfico determinista + demo + archivo de ejemplo
```

Las pruebas cubren el resumen de la demo, errores/avisos de validación,
completitud y riesgo, detección de duplicados, recomendaciones,
determinismo del gráfico, los tres diccionarios de idioma (conjuntos de
claves equivalentes, selector, preferencia guardada), los tres README
enlazados y el archivo de ejemplo.

## Privacidad

Local y privado por diseño: sin llamadas de red, sin CDN, sin telemetría,
sin cuentas. Los registros de tu colección nunca salen de la máquina; el
único socket es `127.0.0.1:13420`, y solo mientras ejecutas `serve`.

## Límites honestos

- El riesgo es una **heurística de triaje** calculada a partir de los
  metadatos aportados: no es una inspección física ni un sustituto de un
  conservador de películas o de una bóveda adecuada para nitrato. El nitrato
  es inflamable: sigue las normas de seguridad contra incendios de tu
  institución independientemente de cualquier puntuación aquí.
- Las sumas de verificación se validan por su forma (SHA-256 hex), no se
  recalculan contra archivos reales.
- La detección de duplicados compara solo título + año; cortes distintos de
  la misma película se señalarán para tu revisión, no se fusionarán
  automáticamente.
- Los límites del depósito (18 °C, 50% HR) son líneas simples de aviso, no
  normas archivísticas para todo tipo de soporte.

## Licencia

MIT — Copyright (c) 2026 allyxzs. Véase [LICENSE](LICENSE).
