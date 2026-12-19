
import React from "react";
import { BarChart3, DatabaseZap, Home, Info, Languages, Moon, Search, Sun, UserRound, History, AreaChart } from "lucide-react";
import { useApp } from "../context/AppContext";

const links = [
  ["#/", "home", Home],
  ["#/analyze", "analyze", Search],
  ["#/pipeline", "pipeline", DatabaseZap],
  ["#/dashboard", "dashboard", BarChart3],
  ["#/history", "history", History],
  ["#/powerbi", "powerbi", AreaChart],
  ["#/about", "about", Info]
];

export default function Navbar() {
  const { theme, setTheme, lang, setLang, t } = useApp();
  return (
    <nav className="nav">
      <a className="brand" href="#/">
        <span className="brandMark"><span>✦</span></span>
        <span>PulseSearch AI</span>
      </a>
      <div className="navLinks">
        {links.map(([href, key, Icon]) => (
          <a key={href} href={href}><Icon size={17}/><span>{t(key)}</span></a>
        ))}
      </div>
      <div className="navActions">
        <button className="ghostBtn" onClick={() => setLang(lang === "en" ? "fr" : "en")}><Languages size={17}/>{lang.toUpperCase()}</button>
        <button className="ghostBtn" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>{theme === "dark" ? <Sun size={17}/> : <Moon size={17}/>}</button>
      </div>
    </nav>
  );
}
