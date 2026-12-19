import React from "react";
import { useApp } from "../context/AppContext";

export default function About() {
  const { t } = useApp();
  return (
    <main className="page compactPage">
      <h1>{t("aboutTitle")}</h1>
      <p className="lead">Applied AI and data engineering portfolio project by Doha Belghadi. Offline demo uses fictional posts and a keyword classifier; live mode requires credentials.</p>
      <section className="aboutGrid">
        <div className="panel"><h2>Objective</h2><p>Provide a search-engine-like interface where a user enters a topic, collects live public posts, and immediately obtains sentiment, opinion categories, language distribution, engagement metrics, and exportable results.</p></div>
        <div className="panel"><h2>Backend pipeline</h2><p>FastAPI receives the search options, TwitterAPI.io collects live posts, Kafka exposes raw and analyzed streams, OpenAI performs multilingual analysis, and Cassandra stores the final structured data.</p></div>
        <div className="panel"><h2>Dashboarding</h2><p>The web interface displays instant analytics. For BI reporting, the backend prepares a stable Power BI CSV so the same PBIX report can be refreshed after every new run.</p></div>
        <div className="panel"><h2>Demo proof</h2><p>Inspect the live infrastructure through Kafka UI and FastAPI documentation, or run the independent offline demo.</p></div>
      </section>
    </main>
  );
}
