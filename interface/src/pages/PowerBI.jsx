import React,{useEffect,useState} from "react";
import {AreaChart,Download,RefreshCcw} from "lucide-react";
import {api} from "../services/api";
import {useApp} from "../context/AppContext";
export default function PowerBI(){
 const [status,setStatus]=useState(false),[message,setMessage]=useState("");
 const {currentRun}=useApp();
 const refresh=()=>api.powerBIStatus().then(r=>setStatus(r.latest_powerbi_csv_exists)).catch(e=>setMessage(e.message));
 useEffect(()=>{refresh()},[]);
 return <main className="page compactPage"><h1>Power BI integration</h1><p className="lead">Download a typed, spreadsheet-safe CSV and refresh your report in Power BI Desktop.</p>
 <section className="powerGrid"><div className="panel"><h2>Data export</h2><p>{status?"A latest export is available.":"Run an analysis first."}</p><p>Sentiment flags, language, relevance and engagement metrics are included.</p></div><div className="panel actionPanel">
 {status&&<a className="primaryBtn wide" href={api.url("/api/powerbi/latest")}><Download/>Download latest CSV</a>}
 {currentRun?.files?.powerbi&&<a className="secondaryBtn wide" href={api.url(currentRun.files.powerbi)}><Download/>Download selected run</a>}
 <button className="secondaryBtn wide" onClick={refresh}><RefreshCcw/>Refresh status</button>{message&&<p>{message}</p>}</div></section>
 <section className="panel"><h2><AreaChart/> Reporting workflow</h2><ol className="cleanList"><li>Download the export.</li><li>Open Power BI Desktop and select Get Data → Text/CSV.</li><li>Set tweet_id to Text, then apply the Power Query and DAX examples in the repository's dashboard folder.</li><li>Refresh after replacing the CSV with a new run.</li></ol></section></main>;
}
