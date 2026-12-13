/* GameRank Market Intelligence — derived only from saved chart snapshots. */
const MI={a:"",b:""};
function miRaw(date){return (S.all[S.board]?.history||[]).find(x=>iso(x.date)===date)||null}
function miRows(date,chart){
 const raw=miRaw(date);if(!raw)return [];
 return normalizeFor(raw,chart)?.games||[];
}
function miCatalog(){
 const map=new Map(),chart=S.chart;
 for(const raw of (S.all[S.board]?.history||[])){
  for(const g of normalizeFor(raw,chart)?.games||[]){
   if(!map.has(g.id))map.set(g.id,{...g,first:raw.date,last:raw.date,samples:0});
   const x=map.get(g.id);x.last=raw.date;x.samples++;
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
 if(typeof setAppView==="function")setAppView("compare");const target=document.getElementById("competitorCompare");if(target)target.scrollIntoView({behavior:"smooth",block:"start"});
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
 rises.slice(0,4).forEach(x=>items.push({type:"rising",g:x.g,label:"↑ "+x.delta,detail:"第 "+x.old.rank+" 名 → 第 "+x.g.rank+" 名"}));
 drops.slice(0,3).forEach(x=>items.push({type:"falling",g:x.g,label:"↓ "+Math.abs(x.delta),detail:"第 "+x.old.rank+" 名 → 第 "+x.g.rank+" 名"}));
 entrants.slice(0,3).forEach(x=>items.push({type:"new",g:x.g,label:"NEW",detail:"前一自然日未出现在已采集 Top 10"}));
 const rankFlow=x=>{
  if(!x.old)return '<div class="mi-rank-flow new-flow"><span>首次进入当前 Top 10</span><b>NEW</b></div>';
  const from=(x.old.rank-1)/9*100,to=(x.g.rank-1)/9*100;
  return '<div class="mi-rank-flow"><div class="mi-rank-track"><i class="mi-rank-line '+(x.delta>0?'rise':x.delta<0?'drop':'')+'" style="left:'+Math.min(from,to)+'%;width:'+Math.abs(to-from)+'%"></i><em class="old" style="left:'+from+'%"></em><em class="now '+(x.delta>0?'rise':x.delta<0?'drop':'')+'" style="left:'+to+'%"></em></div><div class="mi-rank-labels"><span>前一日 <b>#'+x.old.rank+'</b></span><span>当前 <b>#'+x.g.rank+'</b></span></div></div>';
 };
 if(!items.length)root.innerHTML='<div class="mi-empty">本次比较未发现排名变化或新进 Top 10。</div>';
 else root.innerHTML=items.slice(0,8).map(x=>'<article class="mi-signal"><img src="'+esc(x.g.image)+'" alt="" loading="lazy"><div class="mi-signal-copy"><b>'+esc(x.g.name)+'</b><small>'+esc(x.g.developer)+' · '+esc(genreOf(x.g))+' · '+esc(x.detail)+'</small>'+rankFlow(x)+'</div><span class="mi-badge '+x.type+'">'+esc(x.label)+'</span><button type="button" class="mi-add" data-mi-compare="'+esc(x.g.id)+'">加入对比</button></article>').join("");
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
 const points=series.map(s=>s.rows.map((g,i)=>g?{x:54+i*45,y:24+(g.rank-1)*10.5,rank:g.rank,date:dates[i]}:null));
 const paths=points.map((ps,i)=>{let seg=[];const out=[];ps.forEach(p=>{if(p)seg.push(p);else{if(seg.length>1)out.push(seg);seg=[]}});if(seg.length>1)out.push(seg);return out.map(seg=>'<polyline points="'+seg.map(p=>p.x+","+p.y).join(" ")+'" fill="none" stroke="'+(i?"#df9a3e":"#6658d8")+'" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>').join("")}).join("");
 const dots=points.map((ps,i)=>ps.map(p=>p?'<circle cx="'+p.x+'" cy="'+p.y+'" r="4" fill="'+(i?"#df9a3e":"#6658d8")+'" stroke="#fff" stroke-width="1.8"><title>'+p.date+' · 第 '+p.rank+' 名</title></circle>':"").join("")).join("");
 const labels=dates.map((d,i)=>'<text x="'+(54+i*45)+'" y="146" text-anchor="middle" font-size="9" fill="#858a98">'+d.slice(5)+'</text>').join("");
 const grid=[1,5,10].map(rank=>{const y=24+(rank-1)*10.5;return '<line x1="44" y1="'+y+'" x2="348" y2="'+y+'" stroke="#e9eaf0" stroke-dasharray="3 4"/><text x="35" y="'+(y+3)+'" text-anchor="end" font-size="9" fill="#858a98">#'+rank+'</text>'}).join("");
 const summary=(g,r)=>'<article class="mi-compare-card"><div class="mi-compare-title"><img src="'+esc(g.image)+'" alt="" loading="lazy"><div><b>'+esc(g.name)+'</b><small>'+esc(g.developer)+' · '+esc(genreOf(g))+'</small></div></div><div class="mi-compare-metrics"><div><small>'+esc(date)+' 当前排名</small><strong>'+(r?"#"+r.rank:"—")+'</strong></div><div><small>历史最佳</small><strong>#'+miBest(g.id)+'</strong></div><div><small>收录样本</small><strong>'+(g.samples||0)+'</strong></div></div></article>';
 root.innerHTML='<div class="mi-compare-grid">'+summary(ga,ra)+summary(gb,rb)+'</div><div class="mi-chart-wrap"><div class="mi-chart-heading">最近七个自然日 · '+(S.chart==="free"?"免费榜":"付费榜")+' <span>越靠上，排名越高</span></div><svg class="mi-rank-chart" viewBox="0 0 360 160" role="img" aria-label="竞品七日排名对比，纵轴为排名，越靠上排名越高">'+grid+paths+dots+labels+'</svg><div class="mi-legend"><span><i></i>'+esc(ga.name)+'</span><span><i class="gold"></i>'+esc(gb.name)+'</span></div><small class="mi-footnote">图中断点表示该日期没有该榜单快照或游戏未进入 Top 10；不补造第 11 名。</small></div>';
}
function miBest(id){
 const vals=[];for(const raw of (S.all[S.board]?.history||[])){const g=normalizeFor(raw,S.chart)?.games.find(x=>x.id===id);if(g)vals.push(g.rank)}
 return vals.length?Math.min(...vals):"—";
}
function miOpportunity(snap){
 const root=$("#opportunityList"),meta=$("#opportunityMeta");if(!root)return;
 if(!snap){root.innerHTML='<div class="mi-empty">暂无可分析数据。</div>';return}
 const dates=miDateRange(snap.date,7),observed=dates.map(d=>({date:d,raw:miRaw(d)})).filter(x=>x.raw);
 const comparable=observed.length>=2,first=comparable?observed[0]:null,latest=miRaw(snap.date);
 meta.textContent="窗口 "+dates[0]+" 至 "+snap.date+" · 实际可用快照 "+observed.length+" 天";
 const charts=["free","paid"],stats=new Map();
 const ensure=tag=>{if(!stats.has(tag))stats.set(tag,{tag,free:0,paid:0,freeAvg:null,paidAvg:null,freeOld:0,paidOld:0});return stats.get(tag)};
 for(const chart of charts){
  const now=normalizeFor(latest,chart)?.games||[],old=first?normalizeFor(first.raw,chart)?.games||[]:[];
  for(const g of now){const x=ensure(genreOf(g));x[chart]++;x[chart+"Avg"]=(x[chart+"Avg"]||0)+g.rank}
  for(const g of old)ensure(genreOf(g))[chart+"Old"]++;
 }
 const rows=[...stats.values()].map(x=>{for(const c of charts)if(x[c])x[c+"Avg"]=(x[c+"Avg"]||0)/x[c];x.growth=comparable?(x.free+x.paid)-(x.freeOld+x.paidOld):null;return x})
  .sort((a,b)=>(b.growth??0)-(a.growth??0)||b.free+b.paid-a.free-a.paid);
 if(!rows.length){root.innerHTML='<div class="mi-empty">这段时间没有足够的 Top 10 数据。</div>';return}
 const bar=(label,old,now,kind)=>'<div class="mi-op-bar-row"><span>'+label+'</span><div class="mi-op-track">'+(comparable?'<i class="baseline" style="width:'+(old*10)+'%"></i>':'')+'<i class="current '+kind+'" style="width:'+(now*10)+'%"></i></div><small>'+(comparable?old+' → ':'当前 ' )+'<b>'+now+'</b></small></div>';
 const best=rows[0],weak=[...rows].sort((a,b)=>(a.growth??0)-(b.growth??0))[0];
 const highlights=comparable
  ?'<div class="mi-opportunity-highlights"><div><small>席位增加最多</small><b>'+esc(best.tag)+'</b><strong class="'+(best.growth>0?'positive':'')+'">'+(best.growth>0?'+':'')+best.growth+'</strong></div><div><small>席位减少最多</small><b>'+esc(weak.tag)+'</b><strong class="'+(weak.growth<0?'negative':'')+'">'+weak.growth+'</strong></div></div>'
  :'<div class="mi-opportunity-highlights"><div><small>比较状态</small><b>暂不可比</b><strong>—</strong></div><div><small>当前类型样本</small><b>'+rows.length+' 类</b><strong>只展示当前分布</strong></div></div>';
 root.innerHTML='<div class="mi-opportunity-summary"><b>近七日类型席位变化</b><strong>'+observed.length+' / 7 天有快照</strong><small>起点：'+(first?.date||"不可比")+' · 当前：'+snap.date+' · 每榜最多 10 个席位</small></div>'+highlights+'<div class="mi-opportunity-bars">'+rows.map(x=>'<article class="mi-op-genre"><div class="mi-op-title"><b>'+esc(x.tag)+'</b><strong class="'+(x.growth>0?'positive':x.growth<0?'negative':'')+'">'+(x.growth===null?"—":(x.growth>0?"+":"")+x.growth+" 席")+'</strong></div>'+bar("免费榜",x.freeOld,x.free,"free")+bar("付费榜",x.paidOld,x.paid,"paid")+'</article>').join("")+'</div><p class="mi-footnote">'+(comparable?"每组条形分别表示窗口首个可用快照（浅色）与当前所选日期（实色）的 Top 10 类型数量；变化 = 两榜席位合计差值。":"只有一个可用快照，条形仅显示当前类型分布，不计算席位变化。")+'样本仅限 Top 10，不代表整个市场份额；类型标签为项目归类。</p>';
}
function renderMarketIntelligence(snap){miRadar(snap);miCompare(snap);miOpportunity(snap)}
document.addEventListener("change",e=>{if(e.target?.id==="competitorA"){MI.a=e.target.value;renderMarketIntelligence(chosen())}if(e.target?.id==="competitorB"){MI.b=e.target.value;renderMarketIntelligence(chosen())}});
document.addEventListener("click",e=>{const b=e.target.closest("[data-mi-compare]");if(b)miSetCompare(b.dataset.miCompare)});
