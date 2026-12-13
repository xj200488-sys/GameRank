/* GameRank focused experience: three essential views with restrained motion. */
(function(){
 const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
 function setView(view){
  if(!["ranking","movement","trend"].includes(view))view="ranking";
  document.body.dataset.view=view;
  $$(".product-tab").forEach(b=>{const on=b.dataset.productView===view;b.classList.toggle("active",on);b.setAttribute("aria-current",on?"page":"false")});
  $$(".product-view").forEach(el=>{el.hidden=el.dataset.viewPanel!==view});
  window.scrollTo({top:0,behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"});
 }
 function shell(){
  const wrap=$(".wrap"),oldNav=$(".view-tabs"),switcher=$(".chart-switch");
  if(!wrap||!oldNav||!switcher)return;
  const nav=document.createElement("nav");nav.className="product-nav";nav.setAttribute("aria-label","GameRank 主导航");
  nav.innerHTML=[["ranking","排行榜","01"],["movement","排名变化","02"],["trend","七日趋势","03"]].map(x=>'<button class="product-tab '+(x[0]==="ranking"?"active":"")+'" data-product-view="'+x[0]+'" type="button" aria-current="'+(x[0]==="ranking"?"page":"false")+'"><small>'+x[2]+'</small><span>'+x[1]+'</span></button>').join("");
  oldNav.replaceWith(nav);
  const global=document.createElement("div");global.className="global-chart-switch";global.append(switcher);nav.after(global);
  const main=document.createElement("main");main.className="product-views";
  const make=(key,id)=>{const el=document.createElement("section");el.className="product-view";el.dataset.viewPanel=key;el.id=id;el.hidden=key!=="ranking";main.append(el);return el};
  make("ranking","view-ranking").append($("#rankingPanel"));
  make("movement","view-movement").append($(".highlight-panel"));
  make("trend","view-trend").append($("#advancedAnalytics"));
  ["#marketRadar","#competitorCompare","#marketOpportunity","#genreTrends","#topPodium"].forEach(sel=>$(sel)?.remove());
  const mh=$(".highlight-panel .panelhead h2");if(mh)mh.textContent="今天，哪些游戏发生了变化？";
  const ms=$("#highlightSubtitle");if(ms)ms.textContent="只比较相邻自然日都有真实快照的排名。";
  const th=$("#advancedAnalytics .panelhead h2");if(th)th.textContent="一款游戏，最近七天的排名轨迹";
  const ts=$("#advancedAnalytics .panelhead p");if(ts)ts.textContent="选择游戏，查看每日名次；缺少快照或未进入 Top 10 时保留空档。";
  $("#advancedAnalytics")?.querySelectorAll(".analytics-card:not(.wide)").forEach(el=>el.remove());
  wrap.insertBefore(main,$(".foot"));
  nav.addEventListener("click",e=>{const b=e.target.closest("[data-product-view]");if(b)setView(b.dataset.productView)});
 }
 window.setAppView=setView;shell();setView("ranking");
})();
