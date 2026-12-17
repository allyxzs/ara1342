"""Trilingual (EN/PT/ES) dark silver-blue film-can dashboard page."""

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 1342 · Classic Cinema Archive</title>
<style>
:root{--bg:#070c16;--panel:rgba(22,35,58,.66);--line:rgba(159,190,232,.22);
--ink:#eaf2ff;--mut:#93a7c4;--silver:#c7d6ee;--blue:#57c8ff;--mint:#6ee7c8;
--amber:#ffb454;--red:#ff5d73}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);
background:radial-gradient(900px 480px at 85% -10%,#1d3a66 0,transparent 60%),
radial-gradient(700px 420px at -10% 30%,#12314f 0,transparent 55%),var(--bg);
min-height:100vh;padding:22px clamp(14px,4vw,44px) 44px}
header{display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between}
.brand{display:flex;gap:16px;align-items:center;flex-wrap:wrap;min-width:0}
.can{width:64px;height:64px;border-radius:50%;flex:0 0 auto;position:relative;
background:conic-gradient(from 20deg,#dbe7fa,#7d97bd 22%,#eef4ff 40%,#5f789e 58%,#c7d6ee 78%,#42597c);
box-shadow:0 10px 28px rgba(0,0,0,.55),inset 0 0 0 3px rgba(10,16,29,.55)}
.can::after{content:"";position:absolute;inset:24px;border-radius:50%;background:#0a101d;
box-shadow:inset 0 0 0 2px #8fb4e8}
h1{margin:0;font-size:clamp(24px,4vw,38px);letter-spacing:.2px}
h1 .num{color:var(--blue)}
.sub{color:var(--mut);margin-top:4px;max-width:62ch}
.langs{display:flex;gap:6px;background:var(--panel);border:1px solid var(--line);
border-radius:999px;padding:5px;backdrop-filter:blur(10px)}
.langs button{border:0;background:transparent;color:var(--mut);font-weight:700;
padding:8px 16px;border-radius:999px;cursor:pointer;font-size:14px}
.langs button.on{background:linear-gradient(135deg,#dbe7fa,#8fb4e8);color:#0a1424}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:26px 0}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:18px;
backdrop-filter:blur(12px)}
.stat b{display:block;font-size:38px;line-height:1;color:var(--silver)}
.stat span{color:var(--mut);font-size:13px}
h2{font-size:19px;margin:28px 0 14px}
.shelf{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:16px}
.film{background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:18px;
backdrop-filter:blur(12px);overflow-wrap:anywhere}
.film .can{width:92px;height:92px;margin:2px auto 12px}
.film .can::after{inset:35px}
.film .can i{position:absolute;inset:0;display:grid;place-items:center;font-style:normal;
font-weight:800;font-size:19px;color:#0a1424;z-index:1}
.film h3{margin:0 0 4px;font-size:17px;text-align:center}
.meta{color:var(--mut);font-size:13px;text-align:center}
.pills{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin-top:12px}
.pill{border:1px solid var(--line);border-radius:999px;padding:3px 10px;font-size:12px;color:var(--silver)}
.pill.critical{color:var(--red);border-color:var(--red)}
.pill.high{color:var(--amber);border-color:var(--amber)}
.pill.moderate{color:var(--blue);border-color:var(--blue)}
.pill.low{color:var(--mint);border-color:var(--mint)}
.bar{height:9px;border-radius:99px;background:#16233a;margin-top:12px;overflow:hidden}
.bar i{display:block;height:100%;background:linear-gradient(90deg,#57c8ff,#c7d6ee)}
.warn{color:var(--amber);font-size:12px;margin-top:10px}
.err{color:var(--red);font-size:12px;margin-top:10px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:20px;
backdrop-filter:blur(12px)}
textarea{width:100%;min-height:150px;border-radius:14px;border:1px solid var(--line);
background:#0a1322;color:var(--ink);padding:12px;font-family:ui-monospace,monospace;font-size:13px}
.go{margin-top:12px;border:0;border-radius:999px;padding:12px 26px;font-weight:800;cursor:pointer;
background:linear-gradient(135deg,#dbe7fa,#57c8ff);color:#0a1424;font-size:15px}
.rec{margin:6px 0;color:var(--silver)}
.rec b{color:var(--blue)}
footer{color:var(--mut);font-size:13px;margin-top:34px;max-width:78ch}
@media(max-width:560px){.stat b{font-size:30px}.film .can{width:76px;height:76px}
.film .can::after{inset:29px}}
</style>
</head>
<body>
<header>
  <div class="brand"><div class="can" aria-hidden="true"></div>
    <div><h1><span class="num">ARA 1342</span> · <span data-i="title"></span></h1>
    <div class="sub" data-i="subtitle"></div></div>
  </div>
  <nav class="langs" aria-label="Language">
    <button data-lang="en">EN</button><button data-lang="pt">PT</button><button data-lang="es">ES</button>
  </nav>
</header>
<section class="stats" id="stats"></section>
<h2 data-i="shelf"></h2>
<section class="shelf" id="shelf"></section>
<h2 data-i="recommendations"></h2>
<section class="panel" id="recs"></section>
<h2 data-i="analyzeTitle"></h2>
<section class="panel">
  <p class="sub" data-i="analyzeHint"></p>
  <textarea id="input" spellcheck="false"></textarea>
  <button class="go" id="go" data-i="analyze"></button>
  <p class="err" id="error"></p>
</section>
<footer data-i="limits"></footer>
<script>
const I18N={
en:{title:"Classic Cinema Archive",subtitle:"Preserves classic-cinema records and metadata: validation, completeness, preservation risk, duplicates and collection care — fully local.",
films:"films in the archive",avgRisk:"average preservation risk",completeness:"average metadata completeness",
digitized:"digitized prints",shelf:"The shelf — film cans by risk",risk:"risk",complete:"complete",
digitizedTag:"digitized",notDigitized:"not digitized",recommendations:"Preservation recommendations",
analyzeTitle:"Analyze your own records",analyzeHint:"Paste JSON like {\"films\":[{\"title\":\"…\",\"year\":1948,\"format\":\"35mm\",\"condition\":\"fair\"}]} and run the same local analysis.",
analyze:"Analyze records",limits:"Honest limits: risk is a triage heuristic from the metadata you provide, not a physical inspection or a substitute for a film conservator. Nothing leaves this machine: the server listens only on 127.0.0.1.",
digitize_urgently:"Digitize urgently",isolate_nitrate:"Isolate nitrate stock in a rated vault",
add_checksums:"Add SHA-256 checksums",complete_metadata:"Complete the metadata",
fix_errors:"Fix invalid records",review_duplicates:"Review possible duplicate prints",
control_climate:"Bring storage climate under control",none:"No recommendations — the shelf is in good shape."},
pt:{title:"Arquivo de Cinema Clássico",subtitle:"Preserva registros e metadados de cinema clássico: validação, completude, risco de preservação, duplicatas e cuidado do acervo — tudo local.",
films:"filmes no arquivo",avgRisk:"risco médio de preservação",completeness:"completude média dos metadados",
digitized:"cópias digitalizadas",shelf:"A prateleira — latas de filme por risco",risk:"risco",complete:"completo",
digitizedTag:"digitalizado",notDigitized:"não digitalizado",recommendations:"Recomendações de preservação",
analyzeTitle:"Analise seus próprios registros",analyzeHint:"Cole um JSON como {\"films\":[{\"title\":\"…\",\"year\":1948,\"format\":\"35mm\",\"condition\":\"fair\"}]} e rode a mesma análise local.",
analyze:"Analisar registros",limits:"Limites honestos: o risco é uma heurística de triagem a partir dos metadados informados, não uma inspeção física nem substituto de um conservador de filmes. Nada sai desta máquina: o servidor escuta só em 127.0.0.1.",
digitize_urgently:"Digitalizar com urgência",isolate_nitrate:"Isolar o nitrato em cofre apropriado",
add_checksums:"Adicionar checksums SHA-256",complete_metadata:"Completar os metadados",
fix_errors:"Corrigir registros inválidos",review_duplicates:"Revisar possíveis cópias duplicadas",
control_climate:"Controlar o clima do depósito",none:"Sem recomendações — a prateleira está em boa forma."},
es:{title:"Archivo de Cine Clásico",subtitle:"Preserva registros y metadatos de cine clásico: validación, completitud, riesgo de preservación, duplicados y cuidado de la colección — todo local.",
films:"películas en el archivo",avgRisk:"riesgo medio de preservación",completeness:"completitud media de los metadatos",
digitized:"copias digitalizadas",shelf:"El estante — latas de película por riesgo",risk:"riesgo",complete:"completo",
digitizedTag:"digitalizada",notDigitized:"no digitalizada",recommendations:"Recomendaciones de preservación",
analyzeTitle:"Analiza tus propios registros",analyzeHint:"Pega un JSON como {\"films\":[{\"title\":\"…\",\"year\":1948,\"format\":\"35mm\",\"condition\":\"fair\"}]} y ejecuta el mismo análisis local.",
analyze:"Analizar registros",limits:"Límites honestos: el riesgo es una heurística de triaje a partir de los metadatos aportados, no una inspección física ni un sustituto de un conservador de películas. Nada sale de esta máquina: el servidor escucha solo en 127.0.0.1.",
digitize_urgently:"Digitalizar con urgencia",isolate_nitrate:"Aislar el nitrato en una bóveda adecuada",
add_checksums:"Añadir sumas SHA-256",complete_metadata:"Completar los metadatos",
fix_errors:"Corregir registros inválidos",review_duplicates:"Revisar posibles copias duplicadas",
control_climate:"Controlar el clima del depósito",none:"Sin recomendaciones: el estante está en buen estado."}};
let lang=localStorage.getItem("ara1342-lang")||"en";
if(!I18N[lang])lang="en";
let data=null;
const $=s=>document.querySelector(s);
function esc(s){return String(s==null?"—":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
function render(){
  const t=I18N[lang];
  document.documentElement.lang=lang==="pt"?"pt-BR":lang;
  document.title="ARA 1342 · "+t.title;
  document.querySelectorAll("[data-i]").forEach(el=>el.textContent=t[el.dataset.i]||"");
  document.querySelectorAll("[data-lang]").forEach(b=>b.classList.toggle("on",b.dataset.lang===lang));
  if(!data)return;
  $("#stats").innerHTML=[[data.count,t.films],[data.avg_risk,t.avgRisk],
    [data.avg_completeness_pct+"%",t.completeness],[data.digitized_pct+"%",t.digitized]]
    .map(([v,l])=>`<div class="stat"><b>${esc(v)}</b><span>${esc(l)}</span></div>`).join("");
  $("#shelf").innerHTML=data.films.map(f=>`<article class="film">
    <div class="can"><i>${f.risk}</i></div><h3>${esc(f.title)}</h3>
    <div class="meta">${esc(f.year)} · ${esc(f.format)} · ${esc(f.condition)} · ${esc(f.location)}</div>
    <div class="pills"><span class="pill ${f.risk_level}">${t.risk} ${f.risk} · ${f.risk_level}</span>
    <span class="pill">${f.completeness_pct}% ${t.complete}</span>
    <span class="pill">${f.digitized?t.digitizedTag:t.notDigitized}</span></div>
    <div class="bar"><i style="width:${f.completeness_pct}%"></i></div>
    ${f.errors.map(e=>`<div class="err">✕ ${esc(e)}</div>`).join("")}
    ${f.warnings.map(w=>`<div class="warn">⚠ ${esc(w)}</div>`).join("")}</article>`).join("");
  $("#recs").innerHTML=data.recommendations.length
    ?data.recommendations.map(r=>`<p class="rec"><b>${esc(t[r.code]||r.code)}</b> (${r.count}): ${r.titles.map(esc).join(", ")}</p>`).join("")
    :`<p class="rec">${esc(t.none)}</p>`;
}
document.querySelectorAll("[data-lang]").forEach(b=>b.onclick=()=>{
  lang=b.dataset.lang;localStorage.setItem("ara1342-lang",lang);render();});
$("#go").onclick=async()=>{
  $("#error").textContent="";
  try{
    const res=await fetch("/api/arquivo",{method:"POST",headers:{"Content-Type":"application/json"},
      body:$("#input").value});
    const body=await res.json();
    if(!res.ok)throw new Error(body.error||res.status);
    data=body;render();window.scrollTo({top:0,behavior:"smooth"});
  }catch(e){$("#error").textContent=String(e.message||e);}
};
fetch("/api/demo").then(r=>r.json()).then(d=>{
  data=d;
  $("#input").value=JSON.stringify({films:d.films.map(f=>({title:f.title,year:f.year,
    format:f.format,condition:f.condition}))},null,2);
  render();
});
render();
</script>
</body>
</html>
"""
