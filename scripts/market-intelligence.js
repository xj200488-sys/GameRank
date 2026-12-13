/* GameRank Market Intelligence — derived only from saved chart snapshots. */
const MI={a:"",b:""};
function miRaw(date){return (S.all[S.board]?.history||[]).find(x=>iso(x.date)===date)||null}
function miRows(date,chart){
 const raw=miRaw(date);if(!raw)return [];
 return normalizeFor(raw,chart)?.games||[];
}
function miCatalog(){
 const map=new Map();
 for(const raw of (S.all[S.board]?.history||[])){
  for(const chart of ["free","paid"]){
   for(const g of normalizeFor(raw,chart)?.games||[]){
    if(!map.has(g.id))map.set(g.id,{...g,first:raw.date,last:raw.date,freeSamples:0,paidSamples:0});
    const x=map.get(g.id);x.last=raw.date;if(chart==="free")x.freeSamples++;else x.paidSamples++;
   }
  }
 }
 return [...map.values()].sort((a,b)=>a.name.localeCompare(b.name));
}
function miFind(id){return miCatalog().find(g=>g.id===String(id))||null}
function miRank(id,date,chart){return miRows(date,chart).find(g=>g.id===String(id))||null}
function miDateRange(end,count=7){
 const dates=[];const stamp=Date.parse(end+"T00:00:00Z");
 for(let i=count-1;i>=0;i--)dates.push(new Date(stamp-i*86400000).toISOString().slice(0,10));
 return dates;
}
function miSetCompare(id){
 id=String(id||"");if(!id)return;
 if(!MI.a||MI.a===id)MI.a=id;
 else MI.b=id;
 if(MI.a===MI.b)MI.b="";
 const snap=chosen();renderMarketIntelligence(snap);
 const target=document.getElementById("competitorCompare");if(target)target.scrollIntoView({behavior:"smooth",block:"start"});
}
function miRadar(snap){
 const root=$("#radarList"),meta=$("#radarMeta");
 if(!root)return;
 if(!snap?.games?.length){root.innerHTML='<div class="mi-empty">当前日期没有可用榜单样本。</div>';meta.textContent="暂无可分析快照";return}
 const prev=priorCalendarDay(snap),games=snap.games;
 meta.textContent=snap.date+" · "+(prev?"与前一自然日同榜单比较":"前一自然日无快照，暂不判断排名变化");
 if(!prev){root.innerHTML='<div class="mi-empty">缺少 '+new Date(Date.parse(snap.date+"T00:00:00Z")-86400000).toISOString().slice(0,10)+' 的同榜单快照。异动判断已暂停，避免把缺档误认为排名变化。</div>';return}
 const changes=games.map(g=>{const old=prev.games.find(x=>x.id===g.id);return {g,old,delta:old?old.rank-g.rank:null}}).filter(x=>!x.old||x.delta!==0);
 const rises=changes.filter(x=>x.old&&x.delta>0).sort((a,b)=>b.delta-a.delta);
 const drops=changes.filter(x=>x.old&&x.delta<0).sort((a,b)=>a.delta-b.delta);
 const entrants=changes.filter(x=>!x.old);
 const genreGroups=new Map();
 for(const x of rises){const tag=genreOf(x.g);if(!genreGroups.has(tag))genreGroups.set(tag,[]);genreGroups.get(tag).push(x)}
 const clusters=[...genreGroups].filter(([,xs])=>xs.length>=2).sort((a,b)=>b[1].length-a[1].length);
 const items=[];
 rises.slice(0,4).forEach(x=>items.push({type:"rising",g:x.g,label:"上升 "+x.delta,detail:"第 "+x.old.rank+" 名 → 第 "+x.g.rank+" 名"}));
 drops.slice(0,3).forEach(x=>items.push({type:"falling",g:x.g,label:"下降 "+Math.abs(x.delta),detail:"第 "+x.old.rank+" 名 → 第 "+x.g.rank+" 名"}));
 entrants.slice(0,3).forEach(x=>items.push({type:"new",g:x.g,label:"NEW",detail:"前一自然日未出现在已采集 Top 10"}));
 if(!items.length)root.innerHTML='<div class="mi-empty">本次比较未发现排名变化或新进 Top 10。</div>';
 else root.innerHTML=items.slice(0,8).map(x=>'<article class="mi-signal"><img src="'+esc(x.g.image)+'" alt="" loading="lazy"><div class="mi-signal-copy"><b>'+esc(x.g.name)+'</b><small>'+esc(x.g.developer)+' · '+esc(genreOf(x.g))+' · '+esc(x.detail)+'</small></div><span class="mi-badge '+x.type+'">'+esc(x.label)+'</span><button type="button" class="mi-add" data-mi-compare="'+esc(x.g.id)+'">加入对比</button></article>').join("");
 const clusterText=clusters.length?clusters.slice(0,2).map(([tag,xs])=>tag+"有 "+xs.length+" 款游戏同时上升").join("；"):"暂未发现至少两款同类型游戏同时上升";
 $("#radarCluster").textContent=clusterText+"。异动只表示榜单名次变化，不代表下载量或收入变化。";
}
function miCompare(snap){
 const a=$("#competitorA"),b=$("#competitorB"),root=$("#competitorResult");
 if(!a||!b||!root)return;
 const catalog=miCatalog(),opts=catalog.map(g=>'<option value="'+esc(g.id)+'">'+esc(g.name)+'</option>').join("");
 const oldA=a.value,oldB=b.value;
 a.innerHTML=opts;b.innerHTML=opts;
 const ids=(snap?.games||[]).map(g=>g.id);
 if(!MI.a)MI.a=ids[0]||catalog[0]?.id||"";
 if(!MI.b)MI.b=ids.find(id=>id!==MI.a)||catalog.find(g=>g.id!==MI.a)?.id||"";
 a.value=catalog.some(g=>g.id===MI.a)?MI.a:(catalog[0]?.id||"");
 b.value=catalog.some(g=>g.id===MI.b)?MI.b:(catalog.find(g=>g.id!==a.value)?.id||a.value);
 MI.a=a.value;MI.b=b.value;
 if(!catalog.length){root.innerHTML='<div class="mi-empty">历史快照中暂无可比较的游戏。</div>';return}
 const ga=miFind(MI.a),gb=miFind(MI.b),date=snap?.date||"";
 const ra=miRank(MI.a,date,S.chart),rb=miRank(MI.b,date,S.chart);
 const dates=miDateRange(date,7),series=[{g:ga,rows:dates.map(d=>miRank(MI.a,d,S.chart))},{g:gb,rows:dates.map(d=>miRank(MI.b,d,S.chart))}];
 const points=series.map(s=>s.rows.map((g,i)=>g?{x:16+i*44,y:14+(g.rank-1)*10.4,rank:g.rank,date:dates[i]}:null));
 const paths=points.map((ps,i)=>{let seg=[];const out=[];ps.forEach(p=>{if(p)seg.push(p);else{if(seg.length>1)out.push(seg);seg=[]}});if(seg.length>1)out.push(seg);return out.map(seg=>'<polyline points="'+seg.map(p=>p.x+","+p.y).join(" ")+'" fill="none" stroke="'+(i?"#df9a3e":"#6658d8")+'" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>').join("")}).join("");
 const dots=points.map((ps,i)=>ps.map(p=>p?'<circle cx="'+p.x+'" cy="'+p.y+'" r="3.5" fill="'+(i?"#df9a3e":"#6658d8")+'"><title>'+p.date+' · '+p.rank+'</title></circle>':"").join("")).join("");
 const labels=dates.map((d,i)=>'<text x="'+(16+i*44)+'" y="122" text-anchor="middle" font-size="8" fill="#858a98">'+d.slice(5)+'</text>').join("");
 const summary=(g,r)=>'<article class="mi-compare-card"><div class="mi-compare-title"><img src="'+esc(g.image)+'" alt="" loading="lazy"><div><b>'+esc(g.name)+'</b><small>'+esc(g.developer)+' · '+esc(genreOf(g))+'</small></div></div><div class="mi-compare-metrics"><div><small>'+esc(date)+' 当前排名</small><strong>'+(r?"#"+r.rank:"—")+'</strong></div><div><small>历史最佳</small><strong>#'+miBest(g.id)+'</strong></div><div><small>收录样本</small><strong>'+((g.freeSamples||0)+(g.paidSamples||0))+'</strong></div></div></article>';
 root.innerHTML='<div class="mi-compare-grid">'+summary(ga,ra)+summary(gb,rb)+'</div><div class="mi-chart-wrap"><div class="mi-chart-heading">最近七个自然日 · '+(S.chart==="free"?"免费榜":"付费榜")+'</div><svg class="mi-rank-chart" viewBox="0 0 300 130" role="img" aria-label="竞品七日排名对比"><line x1="10" y1="14" x2="290" y2="14" stroke="#ececf1" stroke-dasharray="3 4"/><line x1="10" y1="108" x2="290" y2="108" stroke="#ececf1" stroke-dasharray="3 4"/>'+paths+dots+labels+'</svg><div class="mi-legend"><span><i></i>'+esc(ga.name)+'</span><span><i class="gold"></i>'+esc(gb.name)+'</span></div><small class="mi-footnote">图中断点表示该日期没有该榜单快照或游戏未进入 Top 10；不补造第 11 名。</small></div>';
}
function miBest(id){
 const vals=[];for(const raw of (S.all[S.board]?.history||[]))for(const c of ["free","paid"]){const g=normalizeFor(raw,c)?.games.find(x=>x.id===id);if(g)vals.push(g.rank)}
 return vals.length?Math.min(...vals):"—";
}
function miOpportunity(snap){
 const root=$("#opportunityList"),meta=$("#opportunityMeta");if(!root)return;
 if(!snap){root.innerHTML='<div class="mi-empty">暂无可分析数据。</div>';return}
 const dates=miDateRange(snap.date,7),observed=dates.map(d=>({date:d,raw:miRaw(d)})).filter(x=>x.raw);
 const first=observed[0],latest=miRaw(snap.date);
 meta.textContent="窗口 "+dates[0]+" 至 "+snap.date+" · 实际可用快照 "+observed.length+" 天";
 const charts=["free","paid"],stats=new Map();
 for(const chart of charts){
  const now=normalizeFor(latest,chart)?.games||[];
  const old=first?normalizeFor(first.raw,chart)?.games||[]:[];
  for(const g of now){const tag=genreOf(g);if(!stats.has(tag))stats.set(tag,{tag,free:0,paid:0,freeAvg:null,paidAvg:null,freeOld:0,paidOld:0});const x=stats.get(tag);x[chart]++;x[chart+"Avg"]=(x[chart+"Avg"]||0)+g.rank}
  for(const g of old){const tag=genreOf(g);if(!stats.has(tag))stats.set(tag,{tag,free:0,paid:0,freeAvg:null,paidAvg:null,freeOld:0,paidOld:0});stats.get(tag)[chart+"Old"]++}
 }
 const rows=[...stats.values()].map(x=>{for(const c of charts)if(x[c])x[c+"Avg"]=(x[c+"Avg"]||0)/x[c];x.growth=(x.free+x.paid)-(x.freeOld+x.paidOld);return x}).sort((a,b)=>b.growth-a.growth||b.free+b.paid-a.free-a.paid);
 if(!rows.length){root.innerHTML='<div class="mi-empty">这段时间没有足够的 Top 10 数据。</div>';return}
 root.innerHTML='<div class="mi-opportunity-summary"><b>观察窗口内类型席位变化</b><strong>'+observed.length+' / 7</strong><small>只对实际存在的快照进行比较；窗口首日为 '+(first?.date||"无")+'，末日为 '+snap.date+'。</small></div><div class="mi-opportunity-table"><div class="mi-op-row mi-op-head"><span>游戏类型</span><span>免费榜</span><span>付费榜</span><span>席位变化</span></div>'+rows.map(x=>'<div class="mi-op-row"><b>'+esc(x.tag)+'</b><span>'+x.free+' 款 <small>'+(x.freeAvg?'均位 '+x.freeAvg.toFixed(1):"")+'</small></span><span>'+x.paid+' 款 <small>'+(x.paidAvg?'均位 '+x.paidAvg.toFixed(1):"")+'</small></span><strong class="'+(x.growth>0?"positive":x.growth<0?"negative":"")+'">'+(x.growth>0?"+":"")+x.growth+'</strong></div>').join("")+'</div><p class="mi-footnote">类型席位变化 = 窗口末日 Top 10 中该类型数量 − 窗口首个可用快照的数量。样本仅为榜单前十，不代表整个市场份额；类型标签为项目归类。</p>';
}
function renderMarketIntelligence(snap){miRadar(snap);miCompare(snap);miOpportunity(snap)}
document.addEventListener("change",e=>{if(e.target?.id==="competitorA"){MI.a=e.target.value;renderMarketIntelligence(chosen())}if(e.target?.id==="competitorB"){MI.b=e.target.value;renderMarketIntelligence(chosen())}});
document.addEventListener("click",e=>{const b=e.target.closest("[data-mi-compare]");if(b)miSetCompare(b.dataset.miCompare)});
