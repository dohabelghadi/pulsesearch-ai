import React from "react";
import { Download, FileJson, RefreshCcw } from "lucide-react";
import { useApp } from "../context/AppContext";
import { Bars, Donut, EngagementLine } from "../components/Charts";
import TweetTable from "../components/TweetTable";
import { api } from "../services/api";

function countBy(rows, key) {
  const map = {};
  rows.forEach(row => { const value = row[key] || "unknown"; map[value] = (map[value] || 0) + 1; });
  return Object.entries(map).map(([name, value]) => ({ name, value }));
}

function topItem(items) {
  return items.length ? items.slice().sort((a,b)=>b.value-a.value)[0] : null;
}

export default function Dashboard() {
  const { t, currentRun } = useApp();
  const rows = currentRun?.tweets || currentRun?.results || [];
  if (!rows.length) return <main className="page compactPage"><h1>{t("dashboard")}</h1><div className="panel">{t("noData")} <a href="#/analyze">Run analysis</a></div></main>;

  const sentiments = countBy(rows, "sentiment");
  const categories = countBy(rows, "opinion_category").sort((a,b)=>b.value-a.value).slice(0, 10);
  const languages = countBy(rows, "detected_language");
  const unknown = rows.filter(r=>r.sentiment==="unknown").length;
  const pos = rows.filter(r => r.sentiment === "positive").length;
  const neu = rows.filter(r => r.sentiment === "neutral").length;
  const neg = rows.filter(r => r.sentiment === "negative").length;
  const topCategory = topItem(categories);
  const topSentiment = topItem(sentiments);
  const tied=sentiments.filter(s=>s.value===topSentiment?.value).map(s=>s.name);
  const topic = currentRun.original_topic || currentRun.topic || "latest run";

  return (
    <main className="page compactPage">
      <div className="pageHeader compactHeader">
        <div><span className="eyebrow">{currentRun.mode === "demo" ? "Offline demo · fictional sample" : "Live results"}</span><h1>{t("dashboard")}</h1><p className="lead">{topic} · {rows.length} posts · {currentRun.language_filter || "any language"}</p></div>
        <div className="headerActions">
          <a className="secondaryBtn" href={api.url(currentRun.files.json)}><FileJson size={17}/>{t("exportJson")}</a>
          <a className="secondaryBtn" href={api.url(currentRun.files.csv)}><Download size={17}/>{t("exportCsv")}</a>
          <a className="primaryBtn" href="#/analyze"><RefreshCcw size={17}/>New run</a>
        </div>
      </div>

      {currentRun.notices?.map((n,i)=><div className="statusBox" key={i}>{n}</div>)}
      {unknown>0&&<div className="statusBox">{unknown} invalid or missing labels are marked unknown.</div>}
      <section className="statGrid compactStats">
        <div className="statCard"><span>{t("totalTweets")}</span><strong>{rows.length}</strong></div>
        <div className="statCard"><span>{t("positive")}</span><strong className="green">{pos}</strong></div>
        <div className="statCard"><span>{t("neutral")}</span><strong className="purple">{neu}</strong></div>
        <div className="statCard"><span>{t("negative")}</span><strong className="red">{neg}</strong></div>
      </section>

      <section className="insightStrip">
        <div className="panel miniInsight"><strong>Main signal</strong><span>{tied.length>1 ? "Joint highest: "+tied.join(", ")+".": (topSentiment?.name || "unknown")+" is the most frequent label."}</span></div>
        <div className="panel miniInsight"><strong>Top category</strong><span>{topCategory?.name || "unknown"} appears in {topCategory?.value || 0} posts.</span></div>
        <div className="panel miniInsight"><strong>Processing time</strong><span>{currentRun.metrics?.duration_seconds ?? "—"} seconds · {currentRun.metrics?.valid_labels ?? "—"} valid labels</span></div>
      </section>

      <section className="dashboardGrid">
        <div className="panel"><h2>{t("sentiments")}</h2><Donut data={sentiments}/></div>
        <div className="panel"><h2>{t("categories")}</h2><Bars data={categories}/></div>
        <div className="panel"><h2>{t("languages")}</h2><Bars data={languages}/></div>
        <div className="panel"><h2>Engagement by post index</h2><EngagementLine rows={rows}/></div>
      </section>

      <section className="panel"><div className="sectionHead"><h2>{t("tweets")}</h2><span className="muted">Author, text, hashtags, sentiment, category, engagement</span></div><TweetTable rows={rows}/></section>
    </main>
  );
}
