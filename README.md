# Daily API Monitor — USD/BRL rate + São Paulo weather, with alerts

A small, clean Python script that collects data every day from **two free public APIs**, appends it to one history file, and raises an alert when a value passes a threshold. No API key, no database, no paid service.

Built as a second portfolio demo for freelance data-collection and API automation work. It shows the **Premium gig tier** (scheduled daily collection, alerts, dashboard-ready file), while the first project, [api-data-collector](../api-data-collector), shows a single-API collection into CSV.

## What it does

- Fetches the latest **USD → BRL** rate from the Frankfurter API (`https://api.frankfurter.dev/v1`)
- Fetches the current temperature in **São Paulo** from the Open-Meteo API (`https://api.open-meteo.com`)
- Appends one row per source to `data/history.csv` — it never overwrites past days, and re-running it on the same day does not duplicate rows
- Prints an **ALERT** when USD → BRL is above a threshold (default `5.80`, change it with `--threshold`)

## How to run

Requirements: Python 3.9 or newer. No packages to install.

```bash
python3 main.py
python3 main.py --threshold 6.0
```

Example output:

```
Run date: 2026-12-11 (rate date: 2026-12-10)
USD -> BRL: 5.7119
Sao Paulo temperature: 22.6 C
Rows added: 2, skipped (already saved): 0 -> data/history.csv
No alert: USD/BRL 5.7119 is at or below the threshold 5.8.
```

> Note: the Frankfurter API only returns business days, so the rate date is usually the last business day, while the weather row is dated today.

Run it a second time on the same day and it reports `Rows added: 0, skipped: 2` — the history stays clean.

## Output example — `data/history.csv`

```csv
date,source,metric,value,unit
2026-12-10,frankfurter,USD_BRL,5.7119,BRL per USD
2026-12-11,open-meteo,temperature_sao_paulo,22.6,celsius
```

## Project structure

```
daily-api-monitor/
├── main.py            # The monitor: fetch, append, alert
├── requirements.txt   # Standard library only — nothing to install
├── data/
│   └── history.csv    # Generated output (created by running the script)
└── README.md
```

## How it could be adapted for a client

- **Different APIs:** swap in any JSON API — prices, weather, stock or currency data, public posts.
- **Different alert:** change the metric and the threshold, e.g. "alert when the temperature drops below 10 °C" or "when a price falls below R$ 100".
- **Scheduled runs:** run it daily with cron (Linux/macOS) or Task Scheduler (Windows) to build a growing history file.
- **Google Sheets / dashboard:** the CSV feeds directly into Excel, Google Sheets, Power BI, or a simple chart.
- **Email alert:** the alert line is isolated in `main()`, so sending it by email is a few lines of code.

## Tech

- Python 3, standard library only (`urllib`, `json`, `csv`, `argparse`, `datetime`)
- Timeout (15s) and error handling for network failures and API errors
- No API keys, no secrets, no scraping

---

## Em português

Este projeto coleta todos os dias a cotação do dólar para real e a temperatura atual em São Paulo, usando duas APIs públicas e gratuitas, sem precisar de chave de acesso. Ele adiciona os dados em `data/history.csv` sem apagar os dias anteriores e sem duplicar o mesmo dia, e mostra um ALERTA quando o dólar passa de um valor combinado (padrão R$ 5,80).

Para rodar, basta ter o Python 3 instalado e executar `python3 main.py`.

Ele serve como demonstração do pacote Premium do gig no Fiverr: coleta diária agendada, alertas e arquivo pronto para dashboard.
