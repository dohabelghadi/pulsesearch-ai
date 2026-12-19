import React from "react";
import { ExternalLink } from "lucide-react";
import { useApp } from "../context/AppContext";

export default function Pipeline() {
  const { t } = useApp();
  const steps = ["Search options", "Live collection", "Kafka raw_tweets", "OpenAI analysis", "Kafka analyzed_tweets", "Cassandra", "Power BI CSV"];
  return (
    <main className="page compactPage">
      <h1>{t("pipeline")}</h1>
      <p className="lead">Live mode uses these infrastructure components; offline demo runs without the external services.</p>
      <section className="pipelineStrip">
        {steps.map((s, i) => <div className="pipeNode" key={s}><span>{i+1}</span><strong>{s}</strong></div>)}
      </section>
      <section className="linkGrid">
        <a className="panel linkCard" href="http://localhost:8085" target="_blank" rel="noreferrer"><ExternalLink/> {t("openKafka")}<small>Show raw_tweets and analyzed_tweets message growth.</small></a>
        <a className="panel linkCard" href="http://localhost:8000/docs" target="_blank" rel="noreferrer"><ExternalLink/> Backend API docs<small>FastAPI endpoints: analyze, history, Power BI.</small></a>
        <a className="panel linkCard" href="#/powerbi"><ExternalLink/> Power BI export<small>Download the stable CSV for Power BI.</small></a>
        <div className="panel linkCard"><strong>Cassandra check</strong><code>docker compose exec cassandra cqlsh</code><code>USE ai_tweets;</code><code>SELECT run_id, tweet_id, sentiment, opinion_category FROM analyzed_tweets LIMIT 10;</code></div>
      </section>
    </main>
  );
}
