import React,{useEffect,useState} from "react";
import {useApp} from "../context/AppContext";
import {api} from "../services/api";
export default function History(){
 const {saveRun}=useApp(),[runs,setRuns]=useState([]),[error,setError]=useState("");
 useEffect(()=>{api.history().then(r=>setRuns(r.runs)).catch(e=>setError(e.message));},[]);
 const load=async id=>{try{saveRun(await api.load(id));window.location.hash="#/dashboard";}catch(e){setError(e.message);}};
 return <main className="page"><h1>Run history</h1><p className="lead">Completed runs saved locally by the backend.</p>{error&&<div className="errorBox">{error}</div>}<div className="panel">{runs.length===0?<p>No saved runs.</p>:runs.map(r=><div className="historyItem" key={r.run_id}><div><strong>{r.original_topic}</strong><span>{r.mode} · {r.summary.total} posts</span></div><div className="historyActions"><button onClick={()=>load(r.run_id)}>Open results</button><a className="secondaryBtn" href={api.url("/api/runs/"+r.run_id+"/csv")}>CSV</a></div></div>)}</div></main>;
}