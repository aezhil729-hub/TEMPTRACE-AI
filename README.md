# TEMPTRACE AI

**When cold-chain data disappears, intelligence investigates.**

TEMPTRACE AI is a working hackathon MVP for investigating missing temperature-monitoring data in vaccine, medicine, and perishable-goods shipments.

## What works in this prototype

- Upload a shipment CSV or use the included sample.
- Detect long gaps between consecutive temperature records.
- Flag observed readings outside configurable temperature limits.
- Visualise observed readings and shade monitoring gaps.
- Generate a cautious evidence summary.
- Optionally generate an AI investigation report using Nebius Token Factory.
- Download a text investigation report.

> Safety note: A missing sensor interval is unknown, not proof of a temperature excursion or proof that a shipment is safe. Interpolated values are not actual measurements. This prototype does not make product-release decisions.

## 1. Requirements

- Python 3.10+
- Internet access for installing packages and calling Nebius
- A Nebius Token Factory API key for AI-generated reports (the rest of the app works without it)

## 2. Run locally (Windows)

Open Command Prompt in this project folder:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## 3. Enable Nebius Token Factory

1. Create/sign in to a Nebius Token Factory account.
2. Create an API key in the Token Factory dashboard.
3. Open `.env` and add your key:

```env
NEBIUS_API_KEY=put_your_key_here
NEBIUS_BASE_URL=https://api.tokenfactory.nebius.com/v1/
NEBIUS_MODEL=meta-llama/Meta-Llama-3.1-70B-Instruct
```

4. Restart Streamlit.
5. Click **Generate report with Nebius AI**.

The app uses the OpenAI-compatible Nebius Token Factory API. Keep your API key in `.env`; never put it in frontend code or commit it to GitHub.

If the default model is not available for your account, replace `NEBIUS_MODEL` with a model ID enabled in your Token Factory dashboard.

## 4. CSV format

The CSV must contain:
- A timestamp column named `timestamp`, `time`, `datetime`, or `date`
- A temperature column named `temperature_c`, `temperature`, `temp_c`, or `temp`

Optional columns such as `location` and `event_note` are displayed as supporting shipment evidence.

Example:

```csv
timestamp,temperature_c,location,event_note
2026-12-20 08:00:00,4.2,Warehouse A,Normal reading
2026-12-20 08:15:00,4.4,Warehouse A,Normal reading
2026-12-20 11:45:00,7.4,Transit,Sensor resumed
```

A long gap is detected when the elapsed time between two readings exceeds the median sampling interval by the configured gap threshold.

## 5. Project structure

```text
TEMPTRACE_AI/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── data/
    └── sample_shipment.csv
```

## 6. Suggested demo flow (2–3 minutes)

1. Launch the app and show the sample shipment.
2. Point out the missing three-hour monitoring interval.
3. Click **Investigate shipment** and show the risk overview and gap table.
4. Explain that the chart distinguishes observed readings from unknown intervals.
5. Click **Generate report with Nebius AI** (with your own API key configured).
6. Show the AI report separating observed facts, uncertainty, and recommended human checks.
7. Download the report.

## 7. Current limitations and next steps

This is an MVP, not a validated cold-chain compliance product. It currently detects gaps and observed threshold breaches; it does not establish the actual temperature during a missing interval. Future work can add validated product-specific excursion rules, IoT ingestion, device calibration metadata, weather/power-outage evidence, image/document extraction, audit trails, and evaluation against labelled historical shipments.

## 8. Before submitting

- Add your own screenshots and a short demo video.
- Test Nebius inference with your own API key and a model available to your account.
- Add team/member details and the hackathon-required license.
- Do not upload API keys, private shipment data, or personal information to a public repository.
