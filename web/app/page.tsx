"use client"
import {useEffect,useState} from "react"
import {ShieldCheck,LayoutDashboard,Users,History,Moon,Sun,Plus,Archive,Activity,LogOut,QrCode,Search} from "lucide-react"

type Summary = {
 user:string;staff:boolean;add:boolean;audit:boolean;active:number;archived:number
 page:number;pages:number;total:number;series:{day:string;n:number}[]
 events:{id:number;actor__username:string;action:string;timestamp:string}[]
 rows:{id:string;date:string;rev:number;active:boolean}[]
}

export default function Home(){
 const [data,set]=useState<Summary>(),[bn,lang]=useState(false),[dark,theme]=useState(false)
 const [q,search]=useState(""),[state,filter]=useState(""),[days,range]=useState(""),[page,go]=useState(1)
 const [error,fail]=useState(false),[change,notify]=useState(false)
 const t=(a:string,b:string)=>bn?b:a
 const params=new URLSearchParams({q,state,days,page:String(page)}).toString()
 useEffect(()=>{
   lang(localStorage.language==="bn");theme(localStorage.mode==="dark")
 },[])
 useEffect(()=>{
   const ctrl=new AbortController()
   let timer:ReturnType<typeof setTimeout>
   async function load(){
     try{
       if(document.hidden)return
       const res=await fetch("/api/overview/?"+params,{signal:ctrl.signal,cache:"no-store"})
       if(res.redirected||res.status===403){location.replace("/");return}
       if(!res.ok)throw Error()
       const next:Summary=await res.json()
       if(ctrl.signal.aborted)return
       const newest=next.events[0]?.id
       if(newest && sessionStorage.latest && sessionStorage.latest!==String(newest))notify(true)
       if(newest)sessionStorage.latest=String(newest)
       set(next);fail(false)
     }catch{if(!ctrl.signal.aborted)fail(true)}
     finally{if(!ctrl.signal.aborted)timer=setTimeout(load,15000)}
   }
   timer=setTimeout(load,250)
   return ()=>{ctrl.abort();clearTimeout(timer)}
 },[params])
 const max=Math.max(1,...(data?.series.map(x=>x.n)||[]))
 const active=t("Active","সক্রিয়"),archived=t("Archived","আর্কাইভ")
 const date=(s:string)=>new Date(s).toLocaleDateString(bn?"bn-BD":"en-GB",{month:"short",day:"numeric",timeZone:"UTC"})
 return <div className={dark?"shell dark":"shell"} lang={bn?"bn":"en"}>
  <aside><strong><ShieldCheck/> NID Nexus</strong>
   <a href="#top"><LayoutDashboard/>{t("Overview","সারাংশ")}</a>
   <a href="#records"><Users/>{t("Directory","তালিকা")}</a>
   {data?.audit&&<a href="#events" onClick={()=>notify(false)}><History/>{t("Activity","কার্যক্রম")}{change&&" ●"}</a>}
   {data?.staff&&<a href="/accounts/"><ShieldCheck/>{t("Accounts","অ্যাকাউন্ট")}</a>}
   <a href="/reviews/"><History/>{t("Requests","আবেদন")}</a>
   <a href="/signout/"><LogOut/>{t("Sign out","লগ আউট")}</a>
  </aside>
  <main id="top"><nav><small>{t("Not a government service · Synthetic data only","সরকারি সিস্টেম নয় · শুধু কাল্পনিক তথ্য")}</small>
  <button onClick={()=>{localStorage.language=bn?"en":"bn";lang(!bn)}}>{bn?"English":"বাংলা"}</button>
  <button aria-label="Theme" onClick={()=>{localStorage.mode=dark?"light":"dark";theme(!dark)}}>{dark?<Sun/>:<Moon/>}</button></nav>
  <header><div><h1>{t("Registry overview","নিবন্ধন সারাংশ")}</h1>{data?.user}</div>
  {data?.add&&<a className="cta" href="/new/"><Plus/>{t("New record","নতুন রেকর্ড")}</a>}</header>
  {error&&<p role="alert">{t("Update failed. Retrying…","আবার চেষ্টা হচ্ছে…")}</p>}
  {change&&<button role="status" onClick={()=>notify(false)}>{t("New activity · Dismiss","নতুন কার্যক্রম · বন্ধ করুন")}</button>}
  {!data?<p>{t("Loading…","লোড হচ্ছে…")}</p>:<>
  <div className="cards">
  <article><Users/>{active}<b>{data.active}</b></article>
  <article><Archive/>{archived}<b>{data.archived}</b></article>
  <article><Activity/>{t("Changes · 7 days","পরিবর্তন · ৭ দিন")}
  <div className="bars">{data.series.map(x=><button key={x.day} title={date(x.day)+" · "+x.n}
    style={{height:8+38*x.n/max}} onClick={()=>{range("7");go(1);location.hash="records"}}><span>{x.n}</span></button>)}</div>
  <small>{date(data.series[0].day)} · {date(data.series[6].day)} UTC</small></article></div>
  <section id="records"><header><h2>{t("Directory","রেকর্ড তালিকা")} · {data.total}</h2>
   {data.audit&&<div><a href={"/report/pdf/?"+params}>PDF ↓</a> | <a href={"/report/xlsx/?"+params}>Excel ↓</a></div>}</header>
   <nav><Search/><input aria-label="Reference" placeholder={t("Reference · 4+ characters","রেফারেন্স · অন্তত ৪ অক্ষর")} value={q} onChange={e=>{search(e.target.value);go(1)}}/>
   <select aria-label="Status" value={state} onChange={e=>{filter(e.target.value);go(1)}}><option value="">{t("All statuses","সব অবস্থা")}</option><option value="active">{active}</option><option value="archived">{archived}</option></select>
   <select aria-label="Period" value={days} onChange={e=>{range(e.target.value);go(1)}}><option value="">{t("Any time","সব সময়")}</option>{[7,30,90].map(n=><option key={n} value={n}>{n} {t("days","দিন")}</option>)}</select></nav>
   {!data.rows.length&&<p>{t("No records match these filters.","কোনো রেকর্ড পাওয়া যায়নি।")}</p>}
   {data.rows.map(r=><div className="row" key={r.id}><a href={"/records/"+r.id+"/"}>{r.id}</a><small>{date(r.date)} · v{r.rev}</small>
   <em>{r.active?active:archived}</em>{r.active&&<a aria-label="QR card" href={"/card/"+r.id+"/"}><QrCode/></a>}</div>)}
   <footer><button disabled={data.page===1} onClick={()=>go(data.page-1)}>←</button>{data.page} / {data.pages}<button disabled={data.page>=data.pages} onClick={()=>go(data.page+1)}>→</button></footer>
  </section>
  {data.audit&&<section id="events"><h2>{t("Recent activity","সাম্প্রতিক কার্যক্রম")}</h2>
  {data.events.map(e=><div className="row" key={e.id}>{e.actor__username} · {e.action}<small>{new Date(e.timestamp).toLocaleString(bn?"bn-BD":"en-GB")}</small></div>)}</section>}
  </>}
  </main></div>
}
