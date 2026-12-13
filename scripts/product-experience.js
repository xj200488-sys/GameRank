/* GameRank Product Experience: four focused views, all values derived from saved snapshots. */
(function(){
 const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
 const colors=["#6558d8","#df9a3e","#15966b","#d95c69","#4d8bbd","#8b67b5","#b28a45","#4d9b9a","#bd6b9a","#7a8498"];
 let focus="",timer=null,playIndex=0;
 const days=()=> (S.all[S.board]?.history||[]).map(x=>normalizeFor(x,S.chart)).filter(x=>x&&x.date).sort((a,b)=>a.date.localeCompare(b.date));
 const validDays=()=>days().filter(x=>x.games.length);
 const rank=(day,id)=>day?.games.find(g=>g.id===id)?.rank??null;
 const stop=()=>{if(timer)clearInterval(timer);timer=null;const b=$("#racePlay");if(b){b.textContent="▶ 回放七日";b.setAttribute("aria-pressed","false")}};
 const setDate=d=>{if(!validDays().some(x=>x.date===d))return;S.selected=d;S.open=null;render();};
 function setView(v){
  if(v==="compare")v="lab";
  if(!["home","ranking","movement","lab"].includes(v))v="home";
  document.body.dataset.view=v;
  ["home","ranking","movement","lab"].forEach(k=>{const el=$("#view-"+k);if(el)el.hidden=k!==v;});
  $$(".product-tab").forEach(b=>{const on=b.dataset.productView===v;b.classList.toggle("active",on);b.setAttribute("aria-current",on?"page":"false")});
  stop();window.scrollTo({top:0,behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"});
 }
 window.setAppView=setView;
 function shell(){
  const wrap=$(".wrap"),hero=$(".hero"),nav=$(".view-tabs"),switcher=$(".chart-switch");
  if(!wrap||!nav||!switcher)return;
  const n=document.createElement("nav");n.className="product-nav";n.setAttribute("aria-label","GameRank 主导航");
  n.innerHTML=[["home","今日概览","01"],["ranking","排行榜","02"],["movement","排名竞速","03"],["lab","游戏研究室","04"]].map(x=>'<button class="product-tab '+(x[0]==="home"?"active":"")+'" data-product-view="'+x[0]+'" type="button" aria-current="'+(x[0]==="home"?"page":"false")+'"><small>'+x[2]+'</small><span>'+x[1]+'</span></button>').join("");
  nav.replaceWith(n);
  const main=document.createElement("main");main.className="product-views";
  const views={};
  [["home","view-home"],["ranking","view-ranking"],["movement","view-movement"],["lab","view-lab"]].forEach(x=>{const el=document.createElement("section");el.className="product-view";el.id=x[1];el.hidden=x[0]!=="home";views[x[0]]=el;main.append(el)});
  const move=id=>$("#"+id);
  views.ranking.append(switcher,move("rankingPanel"));
  views.movement.append($(".highlight-panel"),move("marketRadar"));
  views.lab.append(move("competitorCompare"),move("advancedAnalytics"),move("marketOpportunity"),$("#genreTrends")?.closest(".panel"));
  const global=document.createElement("div");global.className="global-chart-switch";global.append(switcher);
  wrap.insertBefore(global,n);wrap.insertBefore(main,$(".foot"));
  const home=document.createElement("div");home.className="home-dashboard";
  home.innerHTML='<section class="home-intro"><div><span class="home-kicker">THE DAILY GAME BRIEF</span><h2>所选日期，哪些游戏正在改变排名？</h2><p id="homeSubline">从每日真实榜单快照中，发现值得关注的变化。</p></div><div class="home-date-pill"><span>当前观察日期</span><strong id="homeDate">读取中</strong></div></section>'+
  '<section class="home-story-grid" id="homeStory"></section>'+
  '<section class="home-podium-section"><div class="product-section-heading"><div><span class="section-kicker">THE TOP THREE</span><h3>所选日期前三名</h3><p>用游戏本身，而不只是数字，认识当前榜单领跑者。</p></div><button class="text-action" data-go="ranking" type="button">查看完整榜单 ↗</button></div><div id="homePodium" class="home-podium"></div></section>'+
  '<section class="race-module"><div class="product-section-heading"><div><span class="section-kicker">RANKING MOTION</span><h3>七日排名竞速</h3><p>选择日期或播放历史快照，观察游戏名次如何移动。纵轴越靠上，排名越高。</p></div><span class="snapshot-count" id="raceCoverage">7 日观察</span></div><div class="race-chart-shell"><div class="race-chart-head"><div><strong id="raceChartTitle">排名轨迹</strong><small id="raceChartSub">按已保存的真实快照绘制</small></div><div class="race-legend" id="raceLegend"></div></div><div id="raceChart" class="race-chart"></div></div><div class="race-controls"><button id="racePlay" class="race-play" type="button">▶ 回放七日</button><input id="raceDate" type="range" min="0" max="0" value="0" step="1" aria-label="选择历史快照日期"><strong id="raceDateLabel">—</strong></div><div class="race-footnote">断点代表该日没有快照，或该游戏未进入 Top 10。此图仅展示每日采集时的榜单位置，不是实时排名回放。</div></section>'+
  '<section class="home-explore"><div><span class="section-kicker">KEEP EXPLORING</span><h3>继续探索游戏市场</h3><p>从排名异动到游戏之间的长期竞争关系。</p></div><div class="home-explore-actions"><button type="button" data-go="movement">发现排名变化 ↗</button><button type="button" data-go="lab">进入游戏研究室 ↗</button></div></section>';
  views.home.append(home);
  n.addEventListener("click",e=>{const b=e.target.closest("[data-product-view]");if(b)setView(b.dataset.productView)});
  main.addEventListener("click",e=>{const b=e.target.closest("[data-go]");if(b)setView(b.dataset.go)});
  $("#racePlay").addEventListener("click",play);
  $("#raceDate").addEventListener("input",e=>{stop();const d=validDays()[Number(e.target.value)];if(d)setDate(d.date)});
  document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
 }
 function compare(snap){
  const prev=priorCalendarDay(snap);if(!snap||!prev)return {prev:null,rise:[],drop:[],fresh:[]};
  const rows=snap.games.map(g=>{const old=prev.games.find(x=>x.id===g.id);return {g,old,delta:old?old.rank-g.rank:null}});
  return {prev,rise:rows.filter(x=>x.old&&x.delta>0).sort((a,b)=>b.delta-a.delta),drop:rows.filter(x=>x.old&&x.delta<0).sort((a,b)=>a.delta-b.delta),fresh:rows.filter(x=>!x.old)};
 }
 function renderHome(){
  const snap=chosen(),arr=validDays();if(!$("#homeDate"))return;
  $("#homeDate").textContent=snap?snap.date:"暂无数据";
  $("#homeSubline").textContent=snap?(S.chart==="free"?"免费榜":"付费榜")+" · 美国区 iPhone Games · 基于每日保存的 Top 10 快照":"当前没有可用快照，请切换到有数据的日期。";
  const c=compare(snap),r=c.rise[0],d=c.drop[0],n=c.fresh[0];
  const cards=[
   ["rise","BIGGEST CLIMBER","最大跃升",r?r.g.name:"—",c.prev&&r?"↑ "+r.delta+" 位 · 当前第 "+r.g.rank+" 名":c.prev?"当前没有可比较的上升":"缺少前一自然日快照"],
   ["drop","BIGGEST DROP","最大回落",d?d.g.name:"—",c.prev&&d?"↓ "+Math.abs(d.delta)+" 位 · 当前第 "+d.g.rank+" 名":c.prev?"当前没有可比较的下降":"缺少前一自然日快照"],
   ["new","NEW ARRIVAL","新进 Top 10",c.prev?c.fresh.length+" 款":"—",n?n.g.name:c.prev?"本日没有新进榜":"缺少前一自然日快照"],
   ["steady","TOP 10 SNAPSHOT","当前榜单样本",(snap?.games.length||0)+" / 10",snap?.source?.provider?"数据来源："+snap.source.provider:"当前日期无快照"]
  ];
  $("#homeStory").innerHTML=cards.map(x=>'<article class="home-story-card '+x[0]+'"><span>'+x[1]+'</span><small>'+x[2]+'</small><strong>'+esc(x[3])+'</strong><p>'+esc(x[4])+'</p></article>').join("");
  $("#homePodium").innerHTML=(snap?.games||[]).slice(0,3).map((g,i)=>'<article class="home-podium-card place-'+(i+1)+'"><span class="podium-medal">'+["01","02","03"][i]+'</span>'+(g.image?'<img src="'+esc(g.image)+'" alt="" loading="lazy" onerror="this.hidden=true">':'<span class="home-art-fallback">G</span>')+'<div><small>RANK #'+g.rank+'</small><strong>'+esc(g.name)+'</strong><span>'+esc(g.developer||"开发者信息未提供")+'</span></div><button type="button" data-game="'+esc(g.id)+'" aria-label="查看游戏七日走势">↗</button></article>').join("")||'<div class="empty">当前日期没有可展示的榜单。</div>';
  $("#homePodium").querySelectorAll("[data-game]").forEach(b=>b.addEventListener("click",()=>{setView("lab");const s=$("#trendGame");if(s){s.value=b.dataset.game;s.dispatchEvent(new Event("change"))}}));
  renderRace();
 }
 function renderRace(){
  const arr=validDays(),snap=chosen(),root=$("#raceChart");if(!root)return;
  const snapshotMap=new Map(arr.map(x=>[x.date,x]));
  const end=snap?Date.parse(snap.date+"T00:00:00Z"):NaN;
  const history=Number.isFinite(end)?Array.from({length:7},(_,i)=>{
    const date=new Date(end-(6-i)*86400000).toISOString().slice(0,10);
    const actual=snapshotMap.get(date);
    return actual||{date,games:[],hasSnapshot:false};
  }):[];
  const idx=arr.findIndex(x=>x.date===S.selected),slider=$("#raceDate");
  slider.max=String(Math.max(arr.length-1,0));slider.value=String(Math.max(idx,0));slider.disabled=arr.length<2;
  $("#raceDateLabel").textContent=snap?.date||"暂无数据";$("#raceCoverage").textContent=history.filter(x=>x.hasSnapshot!==false).length+" / 7 天有快照";
  $("#raceChartTitle").textContent=(S.chart==="free"?"免费榜":"付费榜")+" · TOP 10";
  $("#raceChartSub").textContent=history.length?history[0].date+" — "+history.at(-1).date:"等待真实快照";
  const ids=[...new Set(history.flatMap(x=>x.games.map(g=>g.id)))];
  if(!ids.length){root.innerHTML='<div class="empty">这段时间没有可绘制的榜单快照。</div>';$("#raceLegend").innerHTML="";return}
  const games=ids.map(id=>{const sample=history.find(d=>d.games.some(g=>g.id===id))?.games.find(g=>g.id===id);return {id,name:sample?.name||id,ranks:history.map(d=>rank(d,id)),current:rank(snap,id)}}).sort((a,b)=>(a.current??99)-(b.current??99)).slice(0,10);
  const W=760,H=330,L=48,R=16,T=22,B=42,x=i=>L+(history.length<=1?0:i*(W-L-R)/(history.length-1)),y=r=>T+(r-1)*(H-T-B)/9;
  const grid=[1,3,5,7,10].map(r=>'<g><line x1="'+L+'" y1="'+y(r)+'" x2="'+(W-R)+'" y2="'+y(r)+'" stroke="#ececf2" stroke-dasharray="4 5"/><text x="'+(L-12)+'" y="'+(y(r)+4)+'" text-anchor="end" fill="#9296a4" font-size="11">#'+r+'</text></g>').join("");
  const labels=history.map((d,i)=>'<text x="'+x(i)+'" y="'+(H-10)+'" text-anchor="middle" fill="#858a98" font-size="11">'+d.date.slice(5)+'</text>').join("");
  const traces=games.map((g,i)=>{
   let segments=[],part=[];g.ranks.forEach((v,j)=>{if(v===null){if(part.length)segments.push(part);part=[]}else part.push({x:x(j),y:y(v),v})});if(part.length)segments.push(part);
   const opacity=focus&&focus!==g.id?".16":".9";
   return segments.filter(p=>p.length>1).map(p=>'<polyline class="race-line" points="'+p.map(v=>v.x+","+v.y).join(" ")+'" fill="none" stroke="'+colors[i]+'" stroke-width="'+(focus===g.id?4:2.5)+'" stroke-linecap="round" stroke-linejoin="round" opacity="'+opacity+'"/>').join("")+
    g.ranks.map((v,j)=>v===null?"":'<circle cx="'+x(j)+'" cy="'+y(v)+'" r="'+(j===history.length-1?5:3.4)+'" fill="'+colors[i]+'" stroke="#fff" stroke-width="1.5"><title>'+esc(g.name)+' · '+history[j].date+' · #'+v+'</title></circle>').join("");
  }).join("");
  root.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="最近七个采集日 Top 10 游戏排名轨迹，越靠上排名越高">'+grid+traces+labels+'</svg>';
  $("#raceLegend").innerHTML=games.map((g,i)=>'<button type="button" data-focus="'+esc(g.id)+'" class="'+(focus===g.id?"selected":"")+'"><i style="--legend:'+colors[i]+'"></i><span>'+esc(g.name)+'</span></button>').join("");
  $("#raceLegend").querySelectorAll("[data-focus]").forEach(b=>b.addEventListener("click",()=>{focus=focus===b.dataset.focus?"":b.dataset.focus;renderRace()}));
 }
 function play(){
  const arr=validDays();if(arr.length<2)return;
  if(timer){stop();return}
  playIndex=Math.max(0,arr.findIndex(x=>x.date===S.selected));
  const b=$("#racePlay");b.textContent="Ⅱ 暂停回放";b.setAttribute("aria-pressed","true");
  timer=setInterval(()=>{playIndex=(playIndex+1)%arr.length;setDate(arr[playIndex].date);if(playIndex===arr.length-1)stop()},1100);
 }
 function renderProduct(){
  if(!$("#view-home"))return;
  renderHome();$("#racePlay").disabled=validDays().length<2;
 }
 const baseRender=window.render;
 window.render=function(){const r=baseRender.apply(this,arguments);renderProduct();return r};
 window.renderProductExperience=renderProduct;
 shell();
 $$(".chart-btn").forEach(b=>b.addEventListener("click",()=>{stop();setTimeout(renderProduct,0)}));
 setView("home");renderProduct();
})();