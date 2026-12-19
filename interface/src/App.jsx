
import React, { useEffect, useState, lazy, Suspense } from "react";
import Navbar from "./components/Navbar";
import Home from "./pages/Home";
import Analyze from "./pages/Analyze";
const Dashboard = lazy(() => import("./pages/Dashboard"));
import Pipeline from "./pages/Pipeline";
import PowerBI from "./pages/PowerBI";
import History from "./pages/History";
import About from "./pages/About";

function routeFromHash() {
  return window.location.hash.replace("#", "") || "/";
}

export default function App() {
  const [route, setRoute] = useState(routeFromHash());
  useEffect(() => {
    const handler = () => setRoute(routeFromHash());
    window.addEventListener("hashchange", handler);
    return () => window.removeEventListener("hashchange", handler);
  }, []);

  const Page = route.startsWith("/analyze") ? Analyze :
    route.startsWith("/dashboard") ? Dashboard :
    route.startsWith("/pipeline") ? Pipeline :
    route.startsWith("/powerbi") ? PowerBI :
    route.startsWith("/history") ? History :
    route.startsWith("/about") ? About : Home;

  return <><Navbar/><Suspense fallback={<main className="page">Loading…</main>}><Page/></Suspense><footer>PulseSearch AI · Doha Belghadi</footer></>;
}
