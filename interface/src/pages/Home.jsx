import React from "react";
import { ArrowRight, BarChart3, Database, RadioTower, Search, Sparkles, Zap } from "lucide-react";
import { useApp } from "../context/AppContext";

export default function Home() {
  const { t } = useApp();
  return (
    <main>
      <section className="hero finalHero">
        <div className="heroBg"></div>
        <div className="heroText reveal">
          <span className="eyebrow"><Sparkles size={18}/> Live topic intelligence</span>
          <h1>Search live posts. Stream them. Understand the signal.</h1>
          <p>PulseSearch AI supports a credential-free fictional demo and an opt-in live workflow: live collection, Kafka streaming, OpenAI analysis, Cassandra storage, and Power BI-ready reporting.</p>
          <div className="heroSearch finalSearch">
            <Search size={22}/>
            <span>Try: Morocco, World Cup, AI, Motherhood</span>
            
            <a href="#/analyze">Launch <ArrowRight size={18}/></a>
          </div>
          <div className="heroActions">
            <a className="primaryBtn" href="#/analyze">Try demo or live mode</a>
            <a className="secondaryBtn" href="#/pipeline">See technical pipeline</a>
          </div>
        </div>
        <div className="heroVisual reveal delay">
          <div className="orbit one"><RadioTower/></div>
          <div className="orbit two"><Zap/></div>
          <div className="orbit three"><Database/></div>
          <div className="liveCard"><span>Real flow</span><strong>TwitterAPI.io → Kafka → OpenAI → Cassandra</strong><div className="pulseLine"></div></div>
          <div className="miniChart"><BarChart3 size={80}/></div>
        </div>
      </section>
      <section className="storyGrid finalStory">
        {[
          ["1", "Search", "Choose topic, language, time range, and up to 100 posts."],
          ["2", "Stream", "Raw posts are sent to Kafka and visible in Kafka UI."],
          ["3", "Analyze", "OpenAI labels sentiment, category, language, and explanation."],
          ["4", "Report", "Cassandra stores results and Power BI reads the stable CSV."],
        ].map(([n, title, text]) => <article className="storyCard reveal" key={n}><span className="stepNo">{n}</span><h3>{title}</h3><p>{text}</p></article>)}
      </section>
    </main>
  );
}
