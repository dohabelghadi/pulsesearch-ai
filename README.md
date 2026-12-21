<div align="center">

# PulseSearch AI

### Multilingual Social Media Intelligence · Event-Stream Data Engineering · Applied AI

**Portfolio implementation by Doha Belghadi**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Apache Kafka](https://img.shields.io/badge/Apache%20Kafka-Event%20Streaming-231F20?logo=apachekafka&logoColor=white)](https://kafka.apache.org/)
[![Apache Cassandra](https://img.shields.io/badge/Apache%20Cassandra-NoSQL-1287B1?logo=apachecassandra&logoColor=white)](https://cassandra.apache.org/)
[![OpenAI](https://img.shields.io/badge/OpenAI-LLM%20Analysis-412991?logo=openai&logoColor=white)](https://openai.com/)
[![React](https://img.shields.io/badge/React-18-149ECA?logo=react&logoColor=white)](https://react.dev/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![Power BI](https://img.shields.io/badge/Power%20BI-Reporting-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)

**500 historically analyzed posts · 6 completed historical runs · 6 Docker Compose services · 18 automated tests passed locally**

[Architecture](#2-system-architecture) · [Results](#8-observed-results) · [Evaluation](#9-sentiment-evaluation) · [Reproduction](#11-reproduction) · [Limitations](#13-limitations-and-publication-scope)

</div>

> **Summary.** PulseSearch AI connects on-demand social-media collection, event streaming, multilingual text analysis, NoSQL persistence and interactive analytics in one local application. A FastAPI job coordinates a bounded search; Apache Kafka transports normalized and analyzed messages, OpenAI classifies text relative to the search topic, Cassandra persists results, and a React dashboard and Power BI-compatible exports expose the findings. A separate credential-free demo uses fictional posts and a transparent keyword baseline, allowing the interface and export pipeline to run without any external infrastructure.

| Evidence | Observed outcome |
|:--|--:|
| Historical V6 collected records | 550 |
| Historical V6 analyzed unique post IDs | **500** |
| Historical completed runs | **6** |
| Matching raw/processed/CSV IDs in completed runs | **500 / 500** |
| V2 fictional demo fixture | 42 posts, 3 languages |
| V2 automated tests executed locally | **18 passed** |
| V2 production frontend build | Passed |

*The historical counts come from the original archived V6 output files. The V2 package was validated using offline tests, a mocked live run, a production frontend build and a browser smoke test. A fresh V2 live run, real-service load testing and Power BI Desktop refresh were not performed during packaging.*

## Contents

1. [Problem formulation and scope](#1-problem-formulation-and-scope)
2. [System architecture](#2-system-architecture)
3. [Data collection and normalization](#3-data-collection-and-normalization)
4. [Event streaming and run isolation](#4-event-streaming-and-run-isolation)
5. [Multilingual opinion analysis](#5-multilingual-opinion-analysis)
6. [Persistence, data model and exports](#6-persistence-data-model-and-exports)
7. [Dashboard and Power BI](#7-dashboard-and-power-bi)
8. [Observed results](#8-observed-results)
9. [Sentiment evaluation](#9-sentiment-evaluation)
10. [API, configuration and infrastructure](#10-api-configuration-and-infrastructure)
11. [Reproduction](#11-reproduction)
12. [Testing and engineering decisions](#12-testing-and-engineering-decisions)
13. [Limitations and publication scope](#13-limitations-and-publication-scope)
14. [Troubleshooting and repository structure](#14-troubleshooting-and-repository-structure)

## 1. Problem formulation and scope

### 1.1 Objective

Given a search topic $q$, optional language/time filters and a requested limit $N$, the system collects a bounded set of matching posts. Each accepted post is normalized, analyzed with respect to $q$ and returned as a structured observation. The application also summarizes the resulting sentiment, language and opinion-category distributions and exposes these records through an API, dashboard and CSV export.

The system addresses three connected engineering problems:

- **Ingestion:** transform heterogeneous social-media API responses into one explicit record contract while preserving identifiers and search context.
- **Processing:** transport live messages using Kafka, isolate records by run, perform text inference in batches and persist structured outputs.
- **Consumption:** make the output usable in an application and a business-intelligence tool without requiring consumers to inspect raw API payloads.

### 1.2 Operating modes

| Component | Live mode | Offline demo |
|:--|:--|:--|
| Input data | TwitterAPI.io advanced search or Sorsa search | 42 fictional posts and synthetic engagement |
| Sentiment | Configured OpenAI chat model | Deterministic keyword baseline |
| Language and category | Model-generated language/category | Fixture language; general discussion |
| Kafka / Cassandra | Used | Bypassed entirely |
| Raw and processed snapshots | Local files | Local files |
| Dashboard, history and exports | Available | Available |
| Credentials | User-supplied API keys; explicit opt-in | None |

Demo records are labeled as fictional. They are **not** sampled from current social-media activity and are not substitutes for real live inference.

## 2. System architecture

![PulseSearch AI detailed architecture](docs/architecture.png)

*Figure 1. Implemented V2 pipeline: FastAPI creates a bounded background job, branches between the live and offline execution paths, and returns a common structured result. The live path publishes analyzed Kafka records and inserts directly into Cassandra; the React dashboard reads the API and saved runs, while Power BI reads a generated CSV. There is no direct Cassandra-to-Power BI connector in this implementation.*

### 2.1 Control plane

The React interface submits search settings to `POST /api/jobs`. FastAPI validates the request and assigns a UUID `run_id`; a one-worker thread executor performs the job. The job registry admits only one active job at a time, retains up to ten in-memory entries and returns progress from the actual backend rather than from a simulated timer.

The frontend polls `GET /api/jobs/{run_id}`. Job states are queued, running, complete or failed; the current stage and processed/total counts are updated by the pipeline. Live mode progresses through collection, streaming, analysis, persistence and export; demo mode skips streaming and persistence to external services. Completed runs are recorded independently on disk.

### 2.2 Processing and consumption

The live path first creates a normalized raw JSON snapshot, then transfers messages through Kafka. The consumer reads only the expected IDs for the current run. The analyzer calls the configured model in batches, validates results and merges them with the original metadata. Each analyzed record is subsequently published to `analyzed_tweets` and inserted into Cassandra by the same in-process orchestrator.

The result contract includes records, counts, durations, label validity and file endpoints. The file exporter writes run-specific JSON, CSV and Power BI CSV, plus a stable latest Power BI export. Dashboard charts use the returned records, not separate hard-coded aggregates.

### 2.3 Source-level component mapping

| Layer | Main implementation | Role |
|:--|:--|:--|
| REST and job executor | [backend/api/main.py](backend/api/main.py) | Validation, background job, progress, history and downloads |
| Pipeline | [backend/services/pipeline.py](backend/services/pipeline.py) | Mode selection, stage ordering, resource cleanup |
| Query builder | [backend/services/query_builder.py](backend/services/query_builder.py) | Terms, time windows and search filters |
| API adapter | [backend/tweet_providers/twitterapi_io_provider.py](backend/tweet_providers/twitterapi_io_provider.py) | Pagination, retries, deduplication |
| Producer | [backend/producers/tweet_producer.py](backend/producers/tweet_producer.py) | Acknowledged raw/analyzed publication |
| Consumer | [backend/consumers/tweet_analysis_consumer.py](backend/consumers/tweet_analysis_consumer.py) | Fresh offsets and expected-ID collection |
| Semantic analysis | [backend/openai_analysis/analyzer.py](backend/openai_analysis/analyzer.py) | JSON response contract, validation, ID merge |
| Database | [backend/database/cassandra_client.py](backend/database/cassandra_client.py) | Prepared inserts, primary-key design |
| Offline implementation | [backend/services/demo.py](backend/services/demo.py) | Fictional input and keyword scoring |
| Exports | [backend/services/exports.py](backend/services/exports.py) | Atomic file writes, summary and BI schema |
| UI | [interface/src](interface/src/) | Search, charts, history and downloadable files |
| Deployment | [docker-compose.yml](docker-compose.yml) | Six local services |

## 3. Data collection and normalization

### 3.1 Search construction

The query builder generates a Boolean query from topic variants, hashtag variants and optionally a predefined related-term dictionary. It removes case-insensitive duplicate terms and appends user-specified constraints.

| Search option | Implementation |
|:--|:--|
| Topic | Required non-blank search string, 1–100 characters |
| Search ranking | Latest or Top |
| Language | Any, English (`en`), French (`fr`) or Arabic (`ar`) |
| Time range | None, last 24 hours, 7 days, 30 days or 90 days (UTC bounds) |
| Related-term expansion | Optional, using known topic dictionary entries |
| Exclude reposts / replies | Independently configurable |
| Requested limit | 1–100 at API level |

For a selected topic such as AI, expansion may include artificial intelligence, machine learning, large-language-model terms and hashtags. This is a **dictionary-based query heuristic**, not a trained semantic-retrieval model.

### 3.2 Collection controls

The provider requests the advanced-search endpoint with a cursor, stops at the requested limit or at a maximum of 20 pages, and avoids repeating previously seen cursors. Records are deduplicated by their normalized string tweet ID. For TwitterAPI.io, HTTP 429 and server-side status codes are retried with increasing waiting intervals; individual requests have a 40-second timeout. No missing records are synthesized when the live search returns fewer results than requested.

The provider normalizes:

- **Identity and metadata:** tweet ID, user name, author display name, URL, creation time and source language.
- **Content:** raw text and search query.
- **Engagement:** likes, retweets, replies, quotes and views, represented as integer counts.
- **Run context:** UUID, original topic and execution mode added by the pipeline.

The raw snapshot is stored before analysis; this makes the collection boundary explicit and supports later inspection. Original posts and identifiers are not distributed in the public repository.

## 4. Event streaming and run isolation

### 4.1 Kafka topology

| Topic | Content | Producer/consumer behavior |
|:--|:--|:--|
| `raw_tweets` | Normalized post with run metadata | Producer sends one message per record; consumer collects the current run |
| `analyzed_tweets` | Post metadata plus structured analysis | Producer publishes each analyzed result; no separate downstream consumer is required in this version |

Messages are serialized as UTF-8 JSON and keyed by the pair `run_id:tweet_id`. The local application creates missing topics with one partition and replication factor one. Producer acknowledgements are requested with `acks="all"`, retries enabled, and futures awaited before continuing.

### 4.2 Expected-ID isolation

Let $E_r$ be the set of expected normalized tweet IDs collected for run $r$. The consumer is assigned partitions and seeks to their current end offsets **before** new raw messages are sent. It accepts only messages whose run identifier equals $r$ and whose tweet ID belongs to $E_r$; a dictionary keyed by ID eliminates duplicate accepted messages.

The stage completes only when the set of collected IDs equals (E_r). The timeout is 90 seconds; an incomplete set results in a failed job, rather than a falsely successful analysis. The consumer, producer, analyzer and repository are closed using context-managed cleanup.

This is an **on-demand, bounded event-streaming workflow**. It does not assert exactly-once delivery, distributed fault tolerance, continuous monitoring or transactional consistency between the two sinks.

## 5. Multilingual opinion analysis

### 5.1 Live model contract

The analyzer sends the original topic and batches of `{tweet_id, text}` objects to the configured OpenAI chat model. The default is `gpt-4.1-mini`; the batch size is 10 by default and constrained to 1–25. Temperature is set to 0, with JSON-object response formatting. The prompt requests topic-aware classification and treats post text as untrusted data, not instructions.

Each output is validated before being joined back to its original record.

| Output field | Definition |
|:--|:--|
| `tweet_id` | ID used to match the returned label to an input post |
| `detected_language` | Model-reported language, with selected language names normalized to codes |
| `sentiment` | Positive, neutral or negative |
| `opinion_category` | Short model-generated category; unrelated posts may use `not_relevant` |
| `explanation` | Short natural-language explanation |
| `confidence` | Model self-estimate between 0 and 1; not statistically calibrated |
| `analysis_status` | `ok` or `invalid_response` |

Missing results, duplicate output IDs or invalid schemas cause the corresponding record to receive `sentiment="unknown"`, `opinion_category="unknown"`, null confidence and invalid-response status. The original tweet is retained. Unexpected response IDs are not added as new observations.

The implementation consumes a pretrained model through its API; **there is no fine-tuning, neural-network training, custom embedding model or verified model-accuracy claim**.

### 5.2 Offline keyword baseline

The demo uses a fixed fixture of 42 fictional posts covering three languages. It inserts the requested topic into the text, filters by language and limits the number of records. Timestamps, IDs and engagement are synthetic.

Let $T(x)$ be the set of case-folded Unicode word tokens of text $x$, and let $L_+$ and $L_-$ denote the positive and negative keyword sets. The classifier computes

$$
s_+(x)=|T(x)\cap L_+|,\qquad
s_-(x)=|T(x)\cap L_-|.
$$

It returns positive when $s_+>s_-$, negative when $s_->s_+$, and neutral for a tie. This baseline is transparent but cannot reliably handle negation, sarcasm or nuanced meaning. It uses the fixture language, reports the generic `general_discussion` category and leaves confidence null. It is deliberately not presented as equivalent to live LLM analysis.

## 6. Persistence, data model and exports

### 6.1 Cassandra logical schema

The live pipeline uses the `ai_tweets` keyspace and `analyzed_tweets` table. The composite key is defined as:

```sql
PRIMARY KEY ((run_id), tweet_id)
```

| Key component | Function |
|:--|:--|
| Partition key: `run_id` | Groups all rows belonging to the same execution |
| Clustering key: `tweet_id` | Distinguishes posts within that run |

The remaining columns describe search context, source metadata, text, detected language, sentiment, opinion category, explanation, confidence, engagement and processing time. Cassandra is used as **live-mode persistence**, not currently as the source of the dashboard or Power BI model. The schema uses simple local replication and the insertion uses prepared statements; there is no multi-node HA configuration.

See [init_db.cql](backend/database/init_db.cql) and [cassandra_client.py](backend/database/cassandra_client.py).

### 6.2 File outputs

| Artifact (relative to DATA_DIR) | Purpose |
|:--|:--|
| `raw/<run_id>.json` | Normalized input snapshot |
| `processed/<run_id>.json` | Complete result, records, metrics, notices and download endpoints |
| `exports/<run_id>.csv` | Flat analyzed records for one run |
| `exports/<run_id>_powerbi.csv` | Reporting-oriented schema for one run |
| `exports/latest_powerbi_final_clean.csv` | Stable latest CSV for BI refresh |

JSON and CSV are written via temporary files and atomic replacement. CSV text cells resembling spreadsheet formula prefixes are escaped. Tweet IDs are retained as strings in the data transformation and should be imported as Text in BI tools. The export contains original text, not a fabricated translation column.

### 6.3 Power BI reporting contract (26 columns)

| Group | Fields |
|:--|:--|
| Identity and source | `tweet_id`, `username`, `author_name`, `tweet_url`, `created_at`, `original_text` |
| Analysis | `sentiment`, `opinion_category`, `language`, `relevance`, `explanation`, `confidence`, `analysis_status` |
| Engagement | `likes`, `retweets`, `replies`, `quotes`, `views` |
| Reporting flags | `tweet_count`, `is_positive`, `is_neutral`, `is_negative`, `sentiment_score` |
| Provenance | `search_topic`, `search_query`, `mode` |

The numerical sentiment score is +1 (positive), 0 (neutral), -1 (negative) or null (unknown), so invalid labels are not silently included as neutral values in averages.

## 7. Dashboard and Power BI

![Offline demo dashboard](docs/screenshots/03-demo-dashboard.png)

*Figure 2. Actual V2 offline-demo application screenshot with fictional data. The balanced label distribution and engagement values are demonstration outputs, not real public sentiment.*

The React dashboard uses Recharts to visualize sentiment and category distributions, detected languages and engagement by record index. Results can be downloaded as JSON or CSV, and completed runs reopened from history. The analysis interface also shows the number of collected records, valid-label counts and execution time.

| Homepage | Search interface |
|:--:|:--:|
| ![Homepage](docs/screenshots/01-home.png) | ![Search form](docs/screenshots/02-search.png) |

### BI integration

The Power BI page provides a download for either the selected run or the latest export. The repository includes:

- [Sample CSV](dashboard/sample.csv) generated from fictional posts.
- [Power Query M](dashboard/PowerQuery.m) for parameterized loading and data types.
- [DAX measures](dashboard/Measures.dax) for total/valid/unknown records, sentiment counts and positive rate, engagement, and mean sentiment.
- [Reconstruction guide](dashboard/README.md) for a reusable three-page report.

The recommended engagement measure sums likes, retweets, replies and quotes; views are retained separately. Positive rate uses the number of valid labels as its denominator, rather than treating failures as negative or neutral predictions.

The original PBIX cached real posts and is not redistributed. Report construction and refresh in Power BI Desktop have not been independently retested for V2.

## 8. Observed results

### 8.1 Historical V6 collection and analysis

The original saved source package included seven raw collections and six corresponding completed analyzed runs. Aggregates were computed from the archived JSON/CSV data; no new live experiments were performed for these statistics.

| Search topic | Collected | Analyzed | Positive | Neutral | Negative |
|:--|--:|--:|--:|--:|--:|
| World Cup 2026 | 50 | 50 | 20 | 27 | 3 |
| Morocco | 100 | 100 | 32 | 60 | 8 |
| Motherhood | 50 | 50 | 15 | 18 | 17 |
| Love | 100 | 100 | 76 | 15 | 9 |
| Brazil | 100 | 100 | 21 | 42 | 37 |
| Maroc vs France | 100 | 100 | 22 | 58 | 20 |
| Unmatched collection | 50 | 0 | — | — | — |
| **Total** | **550** | **500** | **186** | **220** | **94** |

The six completed runs account for 500 distinct processed IDs, all matching their associated raw records and CSV files. The seventh collection lacks a corresponding processed file; its cause is not recorded. The full raw collection contains 506 distinct IDs across its 550 records, so 550 is a record count, not a count of unique people or posts.

![Historical sentiment results by topic](docs/results/historical_sentiment.png)

*Figure 3. Positive, neutral and negative model-generated labels from the six archived completed V6 runs.*

| Model-generated label | Count | Share of analyzed records |
|:--|--:|--:|
| Positive | 186 | 37.2% |
| Neutral | 220 | 44.0% |
| Negative | 94 | 18.8% |

These are descriptive distributions from topic-conditioned searches, not representative estimates of overall public opinion or evidence of classification accuracy. Source: [historical_runs.csv](docs/results/historical_runs.csv) and [audit notes](docs/results/README.md).

### 8.2 V2 validation evidence

The credential-free browser demo produced 42 records in one AI-topic run, with 14 positive, 14 neutral and 14 negative labels. CSV download and reopening a saved run worked; no page runtime errors were observed in the recorded smoke test. The improved release additionally passed 18 Python tests and built the React production bundle.

| Validation | Evidence |
|:--|:--|
| Python tests | [Executed test log](docs/results/test_log.txt) |
| React production build | [Build log](docs/results/build_log.txt) |
| Browser demo and download/history | [Browser smoke-test log](docs/results/browser_test_log.txt) |
| Live external APIs, real Kafka/Cassandra connectivity | Not rerun in V2 packaging |
| Independent Power BI refresh | Not retested |

## 9. Sentiment evaluation

### 9.1 Illustrative baseline protocol

The evaluation script compares predictions with the intended labels of **24 separately hand-authored synthetic examples** (not an independently annotated real dataset). It includes examples with ambiguity and negation. The result reflects only the offline keyword baseline.

For $C=3$ sentiment classes, accuracy is the fraction of correctly classified examples; macro-F1 assigns equal weight to the F1 score of each class.

$$
\operatorname{MacroF1}=\frac{1}{3}\sum_{c=1}^{3}\frac{2P_cR_c}{P_c+R_c}.
$$

| Class | Precision | Recall | F1 | Support |
|:--|--:|--:|--:|--:|
| Positive | 0.6250 | 0.5556 | 0.5882 | 9 |
| Neutral | 0.7273 | 1.0000 | 0.8421 | 8 |
| Negative | 0.8000 | 0.5714 | 0.6667 | 7 |
| **Macro-F1** | | | **0.6990** | **24** |

Overall accuracy: **17 / 24 = 70.83%**.

Confusion matrix (rows are intended labels, columns predicted):

| Intended / Predicted | Positive | Neutral | Negative | Unknown |
|:--|--:|--:|--:|--:|
| Positive | 5 | 3 | 1 | 0 |
| Neutral | 0 | 8 | 0 | 0 |
| Negative | 3 | 0 | 4 | 0 |

The errors are consistent with the limitations of a simple token-set classifier. These scores **do not describe the accuracy of OpenAI, any historical labels or a general-purpose multilingual sentiment model**.

### 9.2 Reproducing and extending the evaluation

```bash
python -m evaluation.evaluate
```

Inputs and outputs: [synthetic_labels.csv](evaluation/synthetic_labels.csv), [baseline_results.json](evaluation/baseline_results.json), and [evaluate.py](evaluation/evaluate.py).

For a stronger evaluation, supply an independently labeled, permitted CSV with columns `text,language,label`. Compare the offline baseline and live analyzer on the same examples, documenting the annotation policy, language composition, model name and invalid-response rate.

```bash
python -m evaluation.evaluate --input /path/to/labeled.csv --output evaluation/your_baseline.json
# Optional paid API evaluation, after configuring ALLOW_LIVE=true and your own credentials:
python -m evaluation.evaluate --model live --input /path/to/labeled.csv --output evaluation/your_live.json
```

No paid evaluation was executed when producing this repository.

## 10. API, configuration and infrastructure

### 10.1 Main endpoints

| Method | Endpoint | Function |
|:--|:--|:--|
| GET | `/api/health` | App status, live availability and version |
| POST | `/api/jobs` | Validate input and enqueue a background job (202) |
| GET | `/api/jobs/{run_id}` | Poll status and final result |
| GET | `/api/history` | List up to 30 recent completed disk runs |
| GET | `/api/runs/{run_id}` | Retrieve saved result |
| GET | `/api/runs/{run_id}/{kind}` | Download JSON, CSV, or Power BI CSV |
| GET | `/api/powerbi/status` | Check latest export availability |
| GET | `/api/powerbi/latest` | Download latest report-ready CSV |

Example credential-free request:

```json
{
  "topic": "AI",
  "mode": "demo",
  "limit": 42,
  "query_type": "Latest",
  "time_range": "none",
  "language": null,
  "include_related_terms": true,
  "exclude_retweets": true,
  "exclude_replies": false
}
```

FastAPI Swagger documentation is available at `http://localhost:8000/docs` when the backend is running.

### 10.2 Configuration

| Setting | Default / constraint |
|:--|:--|
| `ALLOW_LIVE` | false |
| `OPENAI_MODEL` | gpt-4.1-mini |
| `OPENAI_BATCH_SIZE` | 10 (clamped to 1–25) |
| `KAFKA_BOOTSTRAP_SERVERS` | localhost:9092 |
| `RAW_TWEETS_TOPIC` | raw_tweets |
| `ANALYZED_TWEETS_TOPIC` | analyzed_tweets |
| `CASSANDRA_HOST` | 127.0.0.1 |
| `CASSANDRA_PORT` | 9042 |
| `CASSANDRA_KEYSPACE` | ai_tweets |
| `DATA_DIR` | Repository data directory |
| `TWITTERAPI_IO_KEY`, `OPENAI_API_KEY` | User-provided secrets; empty by default |

### 10.3 Six-service Docker deployment

| Service | Responsibility | Local access |
|:--|:--|:--|
| ZooKeeper | Kafka coordination in the configured stack | Internal |
| Kafka | Raw and analyzed message topics | localhost:9092 |
| Kafka UI | Topic and message inspection | http://localhost:8085 |
| Cassandra | Structured live-mode persistence | localhost:9042 |
| Backend | FastAPI orchestration | http://localhost:8000 |
| Frontend | Built React application served via Nginx | http://localhost:5173 |

The Compose configuration includes health checks for the supporting infrastructure and local interface bindings for the application services. The offline mode can run only the frontend and backend containers. Full Docker execution is not independently verified in the V2 packaging environment.

## 11. Reproduction

### 11.1 Credential-free local demo

Requirements: Python 3.12 and Node.js 22+ with npm.

Clone the repository:

```bash
git clone https://github.com/dohabelghadi/pulsesearch-ai.git
cd pulsesearch-ai
```

**Terminal 1 — backend, Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-demo.txt
python -m uvicorn backend.api.main:app --host 127.0.0.1 --port 8000
```

For Linux/macOS, replace the activation command with `source .venv/bin/activate`.

**Terminal 2 — frontend**

```bash
cd interface
npm ci
npm run dev
```

Open [http://localhost:5173](http://localhost:5173), choose Analyze → Offline demo and run a topic. The fixture contains at most 42 posts; filtering may reduce the actual count. No external APIs or services are required after dependencies have been installed.

Alternatively, from the repository root:

```bash
python -m scripts.run_demo --topic AI --limit 30
```

### 11.2 Live mode (opt-in)

1. Copy `.env.example` to `.env` and add your OpenAI key and either `TWITTERAPI_IO_KEY` or `SORSA_API_KEY`. The latter selects [Sorsa search](https://api.sorsa.io/migrate-from-twitterapi-io) if both are present. Each page can incur a charge. Sorsa requests are not automatically retried. Set `ALLOW_LIVE=true`. Never commit this file.
2. Install full dependencies using `python -m pip install -r requirements.txt`.
3. Start the infrastructure:

```bash
docker compose up -d zookeeper kafka kafka-ui cassandra
docker compose ps
```

4. Wait for the Kafka and Cassandra services to be healthy.
5. Start the backend and frontend using the commands above.
6. Run a small live request and check the Kafka UI and Cassandra results.

```bash
docker compose exec cassandra cqlsh
```

```sql
USE ai_tweets;
SELECT run_id, tweet_id, sentiment FROM analyzed_tweets LIMIT 10;
```

Live mode may incur API-provider charges. Use credentials and text that you have permission to process and retain.

### 11.3 Containerized application

Only offline application containers:

```bash
docker compose up --build -d backend frontend
```

All six services (configure `.env` for live mode first):

```bash
docker compose up --build -d
docker compose ps
```

Wait for dependencies before live analysis. Stop with `docker compose down`; deleting volumes is not required and would remove persisted infrastructure data if requested explicitly.

## 12. Testing and engineering decisions

### 12.1 Automated validation

```bash
python -m unittest discover -s tests -v
cd interface
npm ci
npm run build
```

The 18 executed tests cover empty queries, filter generation, fixture limits/language selection, keyword predictions, missing and invalid LLM results, duplicate IDs, CSV formula protection, export schema, offline API execution, disabled live mode, repeated pagination cursors, consumer run filtering and mocked live orchestration.

The included [CI workflow](.github/workflows/ci.yml) specifies tests and a frontend build on push or pull request. The local logs establish that these checks ran during packaging; the GitHub Actions result must be checked separately in the repository.

### 12.2 Design choices and rationale

| Decision | Engineering rationale | Evidence available |
|:--|:--|:--|
| Separate live/demo modes | Reproduce the interface and exports without credentials or costs | Offline test + browser smoke test |
| UUID per query run | Isolate results across executions | Verified source and tests |
| Seek fresh Kafka offsets; filter expected IDs | Avoid re-consuming the archive of earlier run messages | Source + mocked consumer test |
| Typed LLM outputs; unknown fallback | Prevent invalid/missing labels from masquerading as neutral | Executed tests |
| Prepared Cassandra inserts | Store normalized analyzed rows using a run-oriented key | Source; real DB not retested |
| Atomic per-run exports | Avoid partially written files and keep prior results accessible | Offline integration |
| Single active worker | Bound concurrent local work and prevent races on latest CSV | Verified source |
| CSV and BI reconstruction recipe | Support BI review without redistributing the real cached PBIX | Export test; Desktop refresh unverified |

These choices are implementation decisions, not controlled performance or scalability benchmarks.

## 13. Limitations and publication scope

1. **On-demand processing:** this implementation performs bounded user-triggered searches; it is not a continuous distributed collection service.
2. **Historical vs new runs:** 500 historical analyzed records came from V6 artifacts. They are not measurements from the new V2 live adapter.
3. **Evaluation scope:** the synthetic baseline score is illustrative; no independent live-model accuracy or cross-language robustness has been measured.
4. **Topic and selection bias:** live results are affected by search queries, available records, ranking and API limits.
5. **LLM limitations:** confidence is self-reported; prompt instructions and schema validation reduce some failures but cannot guarantee relevance, accuracy or resistance to adversarial text.
6. **Durability:** local Kafka replication factor one, in-memory job state, direct dual writes and lack of distributed transactions do not provide exactly-once processing or production HA.
7. **Operational limits:** public deployment would require authentication, authorization, rate limits, TLS, observability, retention controls and secured infrastructure.
8. **External validation:** Docker startup, paid API connectivity and Power BI Desktop refresh were not executed for the V2 release.
9. **Data rights and privacy:** actual post texts, account identifiers, credentials, large environments and the original cached Power BI model are excluded. Review applicable permissions and contributor credit before redistribution.

The original data are represented only by aggregate counts. No blanket reuse license is asserted without the owner's decision.

## 14. Troubleshooting and repository structure

| Problem | Action |
|:--|:--|
| Backend unreachable | Start Uvicorn on port 8000; check `/api/health` |
| React interface does not load | Use Node 22+, run `npm ci`, then `npm run dev` from interface |
| Live mode unavailable | Set `ALLOW_LIVE=true` and both API keys, then restart the backend |
| Kafka or Cassandra unavailable | Check `docker compose ps` and service health; verify host/port configuration |
| No matching posts | Adjust the search and filters explicitly; do not expect fabricated matches |
| Empty or fewer demo records | The fixture has 42 posts and language filtering reduces the maximum |
| Power BI import changes IDs | Set `tweet_id` to Text; use the supplied Power Query and stable CSV path |
| Job already running | Wait for the current job to finish; the application allows a single active job |

```text
pulsesearch-ai/
├── README.md
├── backend/
│   ├── api/                         # REST endpoints and job registry
│   ├── consumers/                   # Kafka topic setup and consumer
│   ├── database/                    # Cassandra repository and CQL
│   ├── openai_analysis/             # LLM analyzer and validation
│   ├── producers/                   # Kafka producers
│   ├── services/                    # query, pipeline, demo, export
│   └── tweet_providers/             # live collection adapter
├── interface/                       # React/Vite, locked dependencies
├── data/sample/                     # fictional posts only
├── dashboard/                       # Power Query, DAX, safe sample CSV
├── docs/
│   ├── architecture.png             # detailed implementation diagram
│   ├── screenshots/                 # actual application previews
│   └── results/                     # historical aggregates and test evidence
├── evaluation/                      # evaluation script and synthetic labels
├── tests/                           # unit/integration tests
├── scripts/run_demo.py              # offline CLI
├── .github/workflows/ci.yml          # automated checks
├── .env.example                     # safe configuration placeholders
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements-demo.txt
└── requirements.txt
```

**Attribution:** Portfolio implementation by **Doha Belghadi**. PulseSearch AI integrates established open-source infrastructure, application frameworks and a pretrained model accessed by API. Historical analysis, synthetic evaluation and implementation validation are separately identified throughout this repository.
