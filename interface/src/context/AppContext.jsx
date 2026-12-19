
import React, { createContext, useContext, useMemo, useState, useEffect } from "react";

const translations = {
  en: {
    home: "Home", analyze: "Analyze", pipeline: "Pipeline", dashboard: "Dashboard", history: "History", powerbi: "Power BI", about: "About", signin: "Sign in",
    heroTitle: "Live social intelligence, from search to insight.",
    heroText: "Search a topic, collect live public posts, stream them through Kafka, analyze them with OpenAI, store them in Cassandra, and generate dashboard-ready analytics.",
    start: "Start analysis", viewPipeline: "View pipeline", topic: "Topic", tweetLimit: "Tweet limit", searchType: "Search type", timeRange: "Time range", tweetLanguage: "Tweet language",
    includeRelated: "Include related terms", excludeRetweets: "Exclude retweets", excludeReplies: "Exclude replies", latest: "Latest", top: "Top", any: "Any", english: "English", french: "French", arabic: "Arabic",
    run: "Run live analysis", liveRun: "Live run in progress", results: "Results", totalTweets: "Total tweets", positive: "Positive", neutral: "Neutral", negative: "Negative",
    sentiments: "Sentiment distribution", categories: "Opinion categories", languages: "Detected languages", tweets: "Tweets", noData: "No live results yet. Run an analysis first.",
    openKafka: "Open Kafka UI", openPowerBI: "Open Power BI report", openPowerBIFolder: "Open Power BI folder", downloadCsv: "Latest CSV path", backendOffline: "Backend is not reachable. Start the FastAPI backend first.",
    profile: "My space", savedRuns: "Saved runs", noHistory: "No saved searches yet.", load: "Load", exportJson: "Export JSON", exportCsv: "Export CSV",
    aboutTitle: "About PulseSearch AI", aboutText: "PulseSearch AI is a Big Data and AI platform for live topic monitoring, multilingual sentiment analysis, and business-intelligence-ready reporting."
  },
  fr: {
    home: "Accueil", analyze: "Analyser", pipeline: "Pipeline", dashboard: "Tableau de bord", history: "Historique", powerbi: "Power BI", about: "À propos", signin: "Connexion",
    heroTitle: "Analyse sociale en direct, de la recherche à l’insight.",
    heroText: "Recherchez un sujet, collectez des tweets publics en direct, envoyez-les via Kafka, analysez-les avec OpenAI, stockez-les dans Cassandra et générez des statistiques prêtes pour Power BI.",
    start: "Lancer l’analyse", viewPipeline: "Voir le pipeline", topic: "Sujet", tweetLimit: "Nombre de tweets", searchType: "Type de recherche", timeRange: "Période", tweetLanguage: "Langue des tweets",
    includeRelated: "Inclure les termes liés", excludeRetweets: "Exclure les retweets", excludeReplies: "Exclure les réponses", latest: "Récents", top: "Populaires", any: "Toutes", english: "Anglais", french: "Français", arabic: "Arabe",
    run: "Lancer l’analyse en direct", liveRun: "Analyse en cours", results: "Résultats", totalTweets: "Total tweets", positive: "Positifs", neutral: "Neutres", negative: "Négatifs",
    sentiments: "Répartition des sentiments", categories: "Catégories d’opinion", languages: "Langues détectées", tweets: "Tweets", noData: "Aucun résultat en direct. Lancez une analyse d’abord.",
    openKafka: "Ouvrir Kafka UI", openPowerBI: "Ouvrir le rapport Power BI", openPowerBIFolder: "Ouvrir le dossier Power BI", downloadCsv: "Chemin CSV actuel", backendOffline: "Backend inaccessible. Lancez d’abord le backend FastAPI.",
    profile: "Mon espace", savedRuns: "Recherches sauvegardées", noHistory: "Aucune recherche sauvegardée.", load: "Charger", exportJson: "Exporter JSON", exportCsv: "Exporter CSV",
    aboutTitle: "À propos de PulseSearch AI", aboutText: "PulseSearch AI est une plateforme Big Data et IA pour le suivi de sujets en direct, l’analyse multilingue du sentiment et les rapports prêts pour Power BI."
  }
};

const AppContext = createContext();

export function AppProvider({ children }) {
  const [theme, setTheme] = useState(localStorage.getItem("ps_theme") || "dark");
  const [lang, setLang] = useState(localStorage.getItem("ps_lang") || "en");
  const [currentRun, setCurrentRun] = useState(() => {
    return null;
  });

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("ps_theme", theme);
  }, [theme]);

  useEffect(() => localStorage.setItem("ps_lang", lang), [lang]);

  const t = (key) => translations[lang]?.[key] || translations.en[key] || key;

  const saveRun = (run) => {
    setCurrentRun(run);
  };

  const value = useMemo(() => ({ theme, setTheme, lang, setLang, t, currentRun, setCurrentRun, saveRun }), [theme, lang, currentRun]);

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export const useApp = () => useContext(AppContext);
