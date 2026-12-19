export const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
async function request(path, options={}) {
  const response=await fetch(API_BASE+path,{...options,headers:{"Content-Type":"application/json",...options.headers}});
  if(!response.ok) {
    const data=await response.json().catch(()=>({}));
    const detail=data.detail;
    throw new Error(typeof detail==="string" ? detail : "Request failed ("+response.status+")");
  }
  return response.json();
}
export const api={
  health:()=>request("/api/health"),
  start:payload=>request("/api/jobs",{method:"POST",body:JSON.stringify(payload)}),
  status:id=>request("/api/jobs/"+encodeURIComponent(id)),
  history:()=>request("/api/history"),
  load:id=>request("/api/runs/"+encodeURIComponent(id)),
  powerBIStatus:()=>request("/api/powerbi/status"),
  url:path=>API_BASE+path
};
