# ARA 1342 · Arquivo de Cinema Clássico

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![Demonstração do ARA 1342](assets/demo.gif)

<img src="assets/logo.svg" alt="Logo do ARA 1342 — uma lata de filme prateada" width="96">

> **Cada rolo contabilizado, cada risco visível na prateleira.**

ARA 1342 · Arquivo de Cinema Clássico — preserva registros e metadados de cinema clássico (família ARA 13xx)

Um agente de arquivo local e privado para acervos de cinema clássico. Ele
valida registros de filmes (título, ano, formato, estado, metadados e
checksum SHA-256), calcula a completude dos metadados e o risco de
preservação de cada cópia, encontra prováveis duplicatas e resume o acervo
com recomendações concretas de cuidado — digitalizar com urgência, isolar o
nitrato, adicionar checksums, completar metadados, corrigir registros
inválidos, revisar duplicatas e controlar o clima do depósito. Tudo roda na
sua máquina: só biblioteca padrão do Python, zero dependências, sem nuvem,
sem telemetria.

## O que ele faz

- **Validação** — erros para título ausente, anos impossíveis (antes de 1888
  ou depois do ano de referência 2026), formatos/estados desconhecidos,
  durações ou contagens de rolos inválidas e checksums que não são resumos
  SHA-256 em hexadecimal; avisos para metadados ausentes, nitrato não
  digitalizado e depósito quente/úmido.
- **Completude** — percentual dos dez campos de metadados acompanhados que
  estão presentes (título, ano, formato, estado, direção, país, duração,
  rolos, checksum, localização).
- **Risco de preservação (0–100)** — estado, suporte de nitrato, idade,
  temperatura/umidade do depósito, checksum ausente, não digitalizado e
  lacunas de metadados, em faixas baixo / moderado / alto / crítico.
- **Duplicatas** — cópias com título normalizado + ano iguais (sem acento e
  sem diferenciar maiúsculas).
- **Resumo do acervo** — contagens por formato, estado, nível de risco e
  década, percentual digitalizado, duração e rolos totais, ano mais antigo e
  mais recente, e a lista de recomendações acima.

## Exemplo (saída real da demo)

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

O acervo da demo é fictício e fixo, então a saída é determinística e funciona
totalmente offline.

![Painel do ARA 1342 — latas de filme prata-azuladas numa prateleira escura](assets/print.png)

![Risco de preservação por filme](assets/grafico.svg)

## Como rodar

Requer Python 3.10+. Nenhuma dependência para instalar.

```bash
./bin/ara1342 demo                          # demo determinística
./bin/ara1342 arquivo exemplo/filmes.json   # analisa seus registros (JSON)
./bin/ara1342 demo --lang pt                # títulos da CLI em en | pt | es
./bin/ara1342 grafico assets/grafico.svg    # regenera o gráfico de risco
./bin/ara1342 serve                         # interface web + API em 127.0.0.1:13420
./bin/ara1342 --version
make test                                   # testes unitários
make check                                  # testes + diff do gráfico + demo + exemplo
```

JSON de entrada: `{"films": [{"title": "…", "year": 1948, "format": "35mm",
"condition": "fair", "director": "…", "country": "PT", "runtime_min": 112,
"reels": 8, "checksum": "<sha256 hex ou null>", "digitized": true,
"location": "Vault B-02", "storage_temp_c": 12, "humidity_pct": 38}]}`.
Formatos: `nitrate-35mm`, `35mm`, `16mm`, `70mm`, `super-8`, `9.5mm`,
`digital`. Estados: `excellent`, `good`, `fair`, `poor`, `critical`.

## Interface web e API

`./bin/ara1342 serve` abre um painel escuro premium em prata azul, com latas
de filme circulares como componente-herói — uma lata por cópia, com o risco
estampado no centro. A interface é completa em **inglês (padrão), português
e espanhol**, com seletor EN/PT/ES visível; a escolha fica salva em
`localStorage` e o idioma do documento acompanha. Você também pode colar o
JSON dos seus registros e rodar a análise na própria página.

O servidor escuta só em `127.0.0.1:13420`:

| Rota | Descrição |
|---|---|
| `GET /` | Painel trilíngue |
| `GET /api/health` | `{"ok": true, "agente": "ara1342", "porta": 13420}` |
| `GET /api/demo` | Análise completa do acervo de demonstração |
| `POST /api/arquivo` | Corpo `{"films": [...]}` → JSON da análise completa |

## Testes

```bash
make test    # python3 -m unittest discover -s tests -v
make check   # testes + diff do gráfico determinístico + demo + arquivo de exemplo
```

Os testes cobrem o resumo da demo, erros/avisos de validação, completude e
risco, detecção de duplicatas, recomendações, determinismo do gráfico, os
três dicionários de idioma (conjuntos de chaves equivalentes, seletor,
preferência salva), os três READMEs linkados e o arquivo de exemplo.

## Privacidade

Local e privado por desenho: sem chamadas de rede, sem CDN, sem telemetria,
sem contas. Os registros do seu acervo nunca saem da máquina; o único socket
é `127.0.0.1:13420`, e só enquanto você roda o `serve`.

## Limites honestos

- O risco é uma **heurística de triagem** calculada dos metadados informados
  — não é inspeção física nem substituto de um conservador de filmes ou de
  um cofre apropriado para nitrato. Nitrato é inflamável: siga as regras de
  segurança contra incêndio da sua instituição independentemente de qualquer
  pontuação aqui.
- Checksums são validados pelo formato (SHA-256 hex), não recalculados
  contra arquivos reais.
- A detecção de duplicatas compara só título + ano; cortes diferentes do
  mesmo filme serão sinalizados para sua revisão, não fundidos
  automaticamente.
- Os limites de depósito (18 °C, 50% UR) são linhas simples de aviso, não
  normas arquivísticas para todo tipo de suporte.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
