# PulseSearch AI

**Multilingual social intelligence and event-stream processing**  
Portfolio implementation · Doha Belghadi

PulseSearch AI turns a topic into a structured, exportable analysis of public posts: collect a bounded search, route messages through Kafka, classify multilingual text, persist analyzed records in Cassandra and explore the results in a React dashboard or Power BI.

The application has two explicitly separated modes:

- **Offline demo (default)**: 42 fictional posts in English, French and Arabic, with a deterministic keyword classifier. No TwitterAPI.io, OpenAI, Kafka or Cassandra connections are made.
- **Live (opt-in)**: API collection, Kafka raw and analyzed topics, topic-aware OpenAI classification, Cassandra persistence and report-ready exports. Live runs have not been re-executed against paid APIs in this release.

## Architecture

![Live and demo pipeline architecture](docs/architecture.png)

| Layer | Implementation |
|---|---|
| Collection | TwitterAPI.io pagination, deduplication, explicit topic/language/time filters |
| Orchestration | FastAPI background jobs, actual stage progress and bounded job queue |
| Messaging | Kafka raw/analyzed topics; per-run identifiers and fresh offsets |
| Analysis | OpenAI JSON response validation; unknown on invalid labels |
| Persistence | Cassandra prepared inserts keyed by run and tweet IDs |
| Analytics | React, Recharts; JSON and spreadsheet-safe CSV; Power BI import |
| Infrastructure | Docker Compose; six services (including backend and frontend) |

This is **on-demand event-stream processing**, not a continuous streaming service. The application is designed for local portfolio use, not an authenticated multi-tenant production service.

## Demo

![Offline demo dashboard](docs/screenshots/03-demo-dashboard.png)

[Home page](docs/screenshots/01-home.png) · [Search form](docs/screenshots/02-search.png)

### Quick start — Windows or Linux/macOS, no API keys needed

Requirements: Python 3.12, Node.js 22+ and npm.

**Terminal 1 (repository root):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-demo.txt
python -m uvicorn backend.api.main:app --host 127.0.0.1 --port 8000
```

On Linux/macOS replace the activation line with `source .venv/bin/activate`.

**Terminal 2:**

```bash
cd interface
npm ci
npm run dev
```

Open http://localhost:5173 and choose **Analyze → Offline demo**. Enter a topic and run. The dashboard reports the number actually returned (the fixture contains 42 posts; filtering by language can reduce it). History, downloads and Power BI-ready CSV work offline. The data are fictional; engagement counts are synthetic and model confidence is left blank for the keyword demo.

FastAPI interactive docs: http://localhost:8000/docs.

Alternative, no browser:

```bash
python -m scripts.run_demo --topic AI --limit 30
```

### Live mode

Live mode may incur costs charged by the API providers. Use your own credentials and permitted collection scope.

1. Copy `.env.example` to `.env` and enter your **own** TwitterAPI.io and OpenAI keys. Set `ALLOW_LIVE=true`.
2. Install full Python dependencies: `python -m pip install -r requirements.txt`.
3. Start the infrastructure: `docker compose up -d zookeeper kafka kafka-ui cassandra`. Wait for healthy services (`docker compose ps`).
4. Start the backend and frontend as in Quick start.
5. Open Analyze and choose Live. Search filters are respected; if a query yields no posts, edit your filters instead of silently expanding the scope.

Kafka UI: http://localhost:8085. The raw and analyzed topics are created by the application. Cassandra inspection:

```bash
docker compose exec cassandra cqlsh
```

```sql
USE ai_tweets;
SELECT run_id, tweet_id, sentiment FROM analyzed_tweets LIMIT 10;
```

### Full Docker deployment

To run only the offline application using containers:

```bash
docker compose up --build -d backend frontend
```

To start all six containers for live-capable local use, configure `.env` first:

```bash
docker compose up --build -d
docker compose ps
```

Wait for Kafka and Cassandra health checks before attempting a live run. Access http://localhost:5173.
Stop with `docker compose down`. Do not remove volumes unless intentionally deleting historical infrastructure data.
Docker images and external service connectivity have not been run here. If you're using existing V6 Kafka topics/schema and local data, back them up before migration.

## Results

The source archive contained 550 collected records across seven collections and 500 distinct analyzed records across six completed runs. The completed runs' JSON and CSV tweet IDs match. One 50-record collection had no completed result.

![Historical sentiment results](docs/results/historical_sentiment.png)

These are **historical V6 model-generated label distributions**, not classifier accuracy, and not new V2 live experiments. See [aggregate run data](docs/results/historical_runs.csv) for the exact counts.

### Evaluation and limitations

`python -m evaluation.evaluate` evaluates the deterministic offline baseline on 24 hand-authored synthetic examples: accuracy **70.83%**, macro-F1 **69.90%**. The small fixture includes ambiguous phrasing and negation; it is an illustrative check, not an independent or real-world benchmark. [Metrics and confusion matrix](evaluation/baseline_results.json).

To evaluate on an independently annotated dataset, provide a CSV with `text,language,label` (labels: positive, neutral, negative) and run:

```bash
python -m evaluation.evaluate --input path/to/your_labeled.csv --output evaluation/your_baseline.json
```

With opt-in live mode and API keys, add `--model live` to evaluate the configured OpenAI model using that same input. Only send texts you have permission to share with the provider. Do not compare the historical label frequencies with accuracy. Model confidence is self-reported and uncalibrated. No independent live model accuracy is claimed.

### Validation

```bash
python -m unittest discover -s tests -v
cd interface
npm ci
npm run build
```

The tests include offline API and export integration, invalid response handling, CSV protection, query validation, mock Kafka message isolation, repeated pagination cursor termination and a mocked live orchestration run. Live credentials, Docker services and Power BI Desktop refresh are not exercised by automated tests.

## Power BI

Download a Power BI CSV from the application, or use the fictional [sample CSV](dashboard/sample.csv).
The [dashboard folder](dashboard/README.md) provides a parameterized Power Query script, DAX measures and a report reproduction guide.

The original PBIX contained cached real post data, so the public package includes a reproducible reporting recipe instead of the original PBIX. The original report can be reused locally after changing its source and removing the untranslated text field. Power BI rendering and refresh require Windows and have not been verified here.

## Repository structure

```text
backend/              FastAPI, live adapters, demo, pipeline, exports
interface/            React dashboard and npm lockfile
data/sample/          Fictional demo fixture
dashboard/            Power BI query, DAX and fictional export
docs/                 Architecture, screenshots and historical aggregates
evaluation/           Synthetic labeled examples and evaluation CLI
tests/                Offline tests and mocked live adapters
scripts/              CLI demonstration
docker-compose.yml    Kafka, ZooKeeper, Kafka UI, Cassandra, backend, frontend
.env.example          Credential placeholders only
.github/workflows/    Test and frontend-build CI
```

## Privacy and operational notes

No original raw or analyzed individual posts, API keys, environments, dependency directories, or PBIX cached model are shipped. Runtime data and credentials are ignored by Git. Live data can include public account identifiers and post text and is stored locally; examine rights, provider terms and retention before any redistribution. For shared or public deployment add authentication, authorization, rate limits, secured infrastructure and a defined retention policy. This local app intentionally has no remote sign-in, and live mode is disabled by default.
