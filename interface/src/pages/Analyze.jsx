import React,{useEffect,useState} from "react";
import {Clock3, Loader2, Search} from "lucide-react";
import {useApp} from "../context/AppContext";
import {api} from "../services/api";
const labels={queued:"Queued",collecting:"Collecting posts",streaming:"Kafka transfer",analyzing:"Analyzing posts",storing:"Writing to Cassandra",exporting:"Preparing exports",complete:"Complete"};
export default function Analyze(){
 const {t,saveRun}=useApp();
 const [form,setForm]=useState({mode:"demo",topic:"AI",limit:42,query_type:"Latest",time_range:"none",language:"",include_related_terms:true,exclude_retweets:true,exclude_replies:false});
 const [running,setRunning]=useState(false),[error,setError]=useState(""),[job,setJob]=useState(null),[live,setLive]=useState(false),[elapsed,setElapsed]=useState(0);
 useEffect(()=>{api.health().then(r=>setLive(r.live_enabled)).catch(()=>{});},[]);
 useEffect(()=>{if(!running)return;const timer=setInterval(()=>setElapsed(s=>s+1),1000);return()=>clearInterval(timer);},[running]);
 const update=(key,value)=>setForm(prev=>({...prev,[key]:value}));
 const run=async e=>{
  e.preventDefault();setRunning(true);setError("");setElapsed(0);setJob({stage:"queued"});
  try{
   const {run_id}=await api.start({...form,limit:Number(form.limit),language:form.language||null});
   for(let n=0;n<900;n++){
    const j=await api.status(run_id);setJob(j);
    if(j.status==="failed")throw new Error(j.error);
    if(j.status==="complete"){saveRun(j.result);window.location.hash="#/dashboard";return;}
    await new Promise(resolve=>setTimeout(resolve,1000));
   }
   throw new Error("Polling timeout. Check History before starting another job.");
  }catch(e){setError(e.message);}finally{setRunning(false);}
 };
 return <main className="page compactPage">
   <h1>{t("analyze")}</h1><p className="lead">Try a fictional sample without credentials, or use the configured live pipeline.</p>
   <form className="panel analyzePanel" onSubmit={run}>
    <label>Run mode<select value={form.mode} onChange={e=>setForm(prev=>({...prev,mode:e.target.value,limit:e.target.value==="demo"?42:50}))} disabled={running}><option value="demo">Offline demo · synthetic posts</option><option value="live" disabled={!live}>Live · TwitterAPI.io, Kafka, OpenAI, Cassandra</option></select></label>
    {!live && <p className="muted">Live mode requires configured API keys and ALLOW_LIVE=true.</p>}
    <label>{t("topic")}<input required maxLength={100} disabled={running} value={form.topic} onChange={e=>update("topic",e.target.value)}/></label>
    <div className="grid4">
     <label>{t("tweetLimit")}<select value={form.limit} onChange={e=>update("limit",e.target.value)} disabled={running}>{(form.mode==="demo"?[20,42]:[20,50,100]).map(n=><option key={n}>{n}</option>)}</select></label>
     <label>{t("tweetLanguage")}<select value={form.language} onChange={e=>update("language",e.target.value)} disabled={running}><option value="">{t("any")}</option><option value="en">English</option><option value="fr">French</option><option value="ar">Arabic</option></select></label>
     {form.mode==="live"&&<><label>{t("searchType")}<select value={form.query_type} onChange={e=>update("query_type",e.target.value)} disabled={running}><option>Latest</option><option>Top</option></select></label>
     <label>{t("timeRange")}<select value={form.time_range} onChange={e=>update("time_range",e.target.value)} disabled={running}>{Object.entries({none:"Any time",last_24h:"24 hours",last_7d:"7 days",last_30d:"30 days",last_90d:"90 days"}).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label></>}
    </div>
    {form.mode==="live"&&<div className="toggleRow">{[["include_related_terms",t("includeRelated")],["exclude_retweets",t("excludeRetweets")],["exclude_replies",t("excludeReplies")]].map(([key,label])=><button type="button" key={key} disabled={running} className={"toggle "+(form[key]?"on":"")} onClick={()=>update(key,!form[key])}><span/>{label}</button>)}</div>}
    <button className="primaryBtn wide" disabled={running}>{running?<Loader2 className="spin"/>:<Search/>}{running?"Processing…":"Run analysis"}</button>
    {running&&<div className="runProgress" aria-live="polite"><div className="progressHead"><Clock3 size={17}/>{labels[job?.stage]||"Queued"} · {elapsed}s elapsed</div>{job?.total>0&&<><progress max={job.total} value={job.processed||0} style={{width:"100%"}}/><span>{job.processed||0} / {job.total} records in this stage</span></>}</div>}
    {error&&<div role="alert" className="errorBox">{error}</div>}
   </form>
 </main>;
}
