/* Inventory dashboard ("Field notes") - interaction & motion. Owned by the ui-designer agent.
   Runs in <head>: the theme is set before first paint, the rest waits for the DOM.
   Sandbox-safe: no alert/confirm/window.open/downloads; clipboard and localStorage are wrapped. No third-party code.

   Motion rule (DESIGN.md section 7): numbers count up and charts draw in ONCE on load (panels: the first time they
   are on screen). Everything else moves only in answer to the reader: chart morphs, the sidebar highlight, the theme
   cross-fade, the calendar expand. prefers-reduced-motion turns all of it off (things just appear). */
(function(){
  'use strict';
  var root=document.documentElement;
  function mq(q){return window.matchMedia?window.matchMedia(q).matches:false;}
  var reduce=mq('(prefers-reduced-motion: reduce)');
  var THEME_KEY='inventory-dashboard-theme',SIDE_KEY='inventory-dashboard-sidebar';
  function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);}catch(e){return null;}}

  // Theme: a host-set data-theme wins; otherwise the reader's saved choice; otherwise the OS setting.
  var saved=store(THEME_KEY);
  if((saved==='light'||saved==='dark')&&!root.hasAttribute('data-theme'))root.setAttribute('data-theme',saved);
  function isDark(){var t=root.getAttribute('data-theme');if(t==='dark')return true;if(t==='light')return false;return mq('(prefers-color-scheme: dark)');}
  function syncDark(){root.classList.toggle('is-dark',isDark());}
  syncDark();

  var canAnimate=!reduce&&('IntersectionObserver' in window)&&!!window.requestAnimationFrame;
  if(canAnimate)root.classList.add('anim');

  function $(s,c){return (c||document).querySelector(s);}
  function $$(s,c){return [].slice.call((c||document).querySelectorAll(s));}
  function readJSON(id){var el=document.getElementById(id);try{return el?JSON.parse(el.textContent):{};}catch(e){return {};}}
  function escH(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function safe(f){try{f();return true;}catch(e){if(window.console)console.error(e);return false;}}
  function visible(el){return !!(el&&el.offsetParent!==null);}

  /* =========================== motion: once on load =========================== */
  // Count a number up from 0 once (~800ms, ease-out). Animates a copy, then restores the exact original text.
  function countUp(k){
    if(!canAnimate||k.dataset.counted)return;k.dataset.counted='1';
    var final=k.textContent,m=final.match(/(\d[\d,]*)(\.\d+)?/);if(!m)return;
    var num=parseFloat((m[1]+(m[2]||'')).replace(/,/g,'')),dec=m[2]?m[2].length-1:0;
    var pre=final.slice(0,m.index),post=final.slice(m.index+m[0].length),commas=m[1].indexOf(',')>=0,t0=0;
    function fmt(v){var s=v.toFixed(dec);if(commas){var p=s.split('.');p[0]=Number(p[0]).toLocaleString('en-US');s=p.join('.');}return pre+s+post;}
    k.setAttribute('aria-label',final);
    function step(t){if(!t0)t0=t;var p=Math.min((t-t0)/800,1),e=1-Math.pow(1-p,3);
      if(p<1){k.textContent=fmt(num*e);requestAnimationFrame(step);}else{k.textContent=final;k.removeAttribute('aria-label');}}
    k.textContent=fmt(0);requestAnimationFrame(step);
  }
  // Panels marked .viz draw their bars / tiles in the first time they are on screen (CSS does the move).
  function drawIn(){
    var els=$$('.viz');
    if(!canAnimate){els.forEach(function(el){el.classList.add('in');});return;}
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},
      {rootMargin:'0px 0px -8% 0px',threshold:0.05});
    els.forEach(function(el){io.observe(el);});
    // keyboard users never land on a tile that hasn't drawn in yet
    document.addEventListener('focusin',function(e){var v=e.target.closest&&e.target.closest('.viz:not(.in)');if(v){v.classList.add('in');io.unobserve(v);}});
    window.addEventListener('beforeprint',function(){els.forEach(function(el){el.classList.add('in');});});
  }

  /* =========================== theme toggle (cross-fade) =========================== */
  function initTheme(){
    var b=$('#theme-toggle');if(!b)return;
    var metas=$$('meta[name="theme-color"]');
    function sync(){var d=isDark();b.setAttribute('aria-pressed',String(d));syncDark();}
    function apply(next){root.setAttribute('data-theme',next);store(THEME_KEY,next);sync();
      metas.forEach(function(m){m.setAttribute('content',next==='dark'?'#0E1412':'#EEF1EE');m.removeAttribute('media');});}
    // The switch applies at once (so fast repeated clicks always land on the right theme); a short CSS colour
    // transition does the cross-fade. (View transitions were dropped: they apply a frame later and lost clicks.)
    var fadeT=0;
    b.addEventListener('click',function(){
      var next=isDark()?'light':'dark';
      if(!reduce){root.classList.add('theming');clearTimeout(fadeT);fadeT=setTimeout(function(){root.classList.remove('theming');},320);}
      apply(next);
    });
    if(window.matchMedia){var cs=window.matchMedia('(prefers-color-scheme: dark)');var f=function(){sync();};
      if(cs.addEventListener)cs.addEventListener('change',f);else if(cs.addListener)cs.addListener(f);}
    sync();
  }

  /* =========================== sidebar: collapse + scroll-spy highlight =========================== */
  var spyUpdate=function(){};
  function initSide(){
    var side=$('#side'),b=$('#side-collapse');if(!side||!b)return;
    function set(c,save){side.classList.toggle('collapsed',c);b.setAttribute('aria-expanded',String(!c));
      var l=$('.lbl',b);if(l)l.textContent=c?'Expand':'Collapse';b.setAttribute('data-tip',c?'Expand sidebar':'Collapse sidebar');
      b.setAttribute('aria-label',c?'Expand sidebar':'Collapse sidebar');
      if(save)store(SIDE_KEY,c?'1':'0');setTimeout(spyUpdate,260);}
    set(store(SIDE_KEY)==='1',false);
    b.addEventListener('click',function(){set(!side.classList.contains('collapsed'),true);});
  }
  function initSpy(){
    var links=$$('[data-spy]'),ids=['today','order','runouts','sales','stuck','data'],secs=[],raf=0,chip=$('#dq-chip'),hl=$('.snav-hl');
    ids.forEach(function(id){var s=document.getElementById(id);if(s)secs.push(s);});
    function moveHl(cur){if(!hl)return;var a=$('.snav a[data-spy="'+cur+'"]');if(!a)return;
      hl.style.setProperty('--hl-y',a.offsetTop+'px');hl.style.height=a.offsetHeight+'px';hl.classList.add('on');}
    function update(){raf=0;var y=window.innerHeight*0.3,cur='today';
      secs.forEach(function(s){if(s.getBoundingClientRect().top<=y)cur=s.id;});
      var d=document.getElementById('data');
      if(d&&window.innerHeight+window.scrollY>=document.documentElement.scrollHeight-4&&d.getBoundingClientRect().top<window.innerHeight)cur='data';
      links.forEach(function(a){if(a.getAttribute('data-spy')===cur)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');});
      if(chip){if(cur==='data')chip.setAttribute('aria-current','true');else chip.removeAttribute('aria-current');}
      moveHl(cur);}
    spyUpdate=update;
    function schedule(){if(!raf)raf=requestAnimationFrame(update);}
    window.addEventListener('scroll',schedule,{passive:true});
    window.addEventListener('resize',schedule);
    window.addEventListener('load',schedule);
    // the first placement must not slide in from the top
    if(hl){hl.style.transition='none';update();requestAnimationFrame(function(){requestAnimationFrame(function(){hl.style.transition='';});});}else update();
  }

  // "Review today's orders": scroll to Order and focus the first supplier card.
  function initJump(){
    $$('[data-focus]').forEach(function(a){a.addEventListener('click',function(e){
      var t=document.getElementById(a.getAttribute('data-focus')),sec=$(a.getAttribute('href'));if(!t||!sec)return;
      e.preventDefault();sec.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'});
      try{t.focus({preventScroll:true});}catch(err){t.focus();}
    });});
  }

  // Quiet disclosure toggles: each opens only its own aria-controls panel.
  function initToggles(){
    document.addEventListener('click',function(e){
      var b=e.target.closest('.tgl');if(!b)return;
      var open=b.getAttribute('aria-expanded')!=='true';b.setAttribute('aria-expanded',String(open));
      var cls=b.getAttribute('data-open-class');
      if(cls){var g=b.closest('[data-pg]');if(g)g.classList.toggle(cls,open);}
      else (b.getAttribute('aria-controls')||'').split(/\s+/).forEach(function(id){var p=document.getElementById(id);if(p)p.hidden=!open;});
      var s=b.querySelector('span');if(s)s.textContent=open?b.getAttribute('data-open-label'):b.getAttribute('data-label');
    });
  }

  /* =========================== item popover (click / tap / Enter / Space; Esc, outside click and x close it) =========================== */
  var POP={},IC={},pop=null,popFrom=null;
  function sparkSVG(v){var w=280,h=40,mx=Math.max.apply(null,v)||1,n=v.length;
    var pts=v.map(function(y,i){return (i*w/(n-1)).toFixed(1)+','+(h-3-y/mx*(h-8)).toFixed(1);}).join(' ');
    return '<svg viewBox="0 0 '+w+' '+h+'" preserveAspectRatio="none" aria-hidden="true"><polyline points="'+pts+'" fill="none" stroke-width="1.75" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>';}
  function chipH(k){return '<span class="chip '+k[0]+'">'+(IC[k[0]]||'')+escH(k[1])+'</span>';}
  function place(){
    if(!pop||pop.hidden||!popFrom)return;
    if(window.innerWidth<768){pop.style.transform='';return;}
    var r=popFrom.getBoundingClientRect(),w=pop.offsetWidth,h=pop.offsetHeight,vw=window.innerWidth,vh=window.innerHeight;
    var x=Math.min(Math.max(8,r.left+r.width/2-w/2),vw-w-8),y=r.bottom+10;
    if(y+h>vh-8)y=r.top-h-10;
    if(y<88){y=Math.max(88,Math.min(vh-h-8,r.top+r.height/2-h/2));x=(r.right+12+w<=vw-8)?r.right+12:Math.max(8,r.left-w-12);}
    pop.style.transform='translate3d('+Math.round(x)+'px,'+Math.round(y)+'px,0)';
  }
  function openPop(key,from,viaKey){
    var d=POP[key];if(!d||!pop)return;
    if(popFrom&&popFrom!==from)popFrom.removeAttribute('aria-expanded');
    var head=d.s?'<span class="th cw-'+d.c+'"><svg viewBox="0 0 48 48" aria-hidden="true"><use href="#'+d.s+'"/></svg></span>'
      :'<span class="pop-ic">'+(IC[d.ic]||IC.info||'')+'</span>';
    var html='<button class="pop-x" id="pop-close" type="button" aria-label="Close">'+(IC.x||'×')+'</button>'
      +(d.h?'<p class="pop-strip">'+escH(d.h)+'</p>':'')
      +'<div class="pop-h">'+head+'<div><p class="pop-t" id="pop-t">'+escH(d.t)+'</p>'+(d.k?chipH(d.k):'')+'</div></div>';
    if(d.f&&d.f.length)html+='<dl class="pop-f">'+d.f.slice(0,4).map(function(f){return '<div><dt>'+escH(f[0])+'</dt><dd>'+escH(f[1])+'</dd></div>';}).join('')+'</dl>';
    if(d.sp)html+='<div class="pop-sp"><span>UNITS SOLD PER DAY · LAST 30 DAYS</span>'+sparkSVG(d.sp)+'</div>';
    if(d.n)html+='<p class="pop-n">'+escH(d.n)+'</p>';
    pop.innerHTML=html;pop.setAttribute('aria-labelledby','pop-t');pop.hidden=false;popFrom=from;from.setAttribute('aria-expanded','true');
    place();
    if(viaKey){var x=$('.pop-x',pop);if(x)x.focus();}
  }
  function closePop(refocus){
    if(!pop||pop.hidden)return false;pop.hidden=true;
    if(popFrom){popFrom.removeAttribute('aria-expanded');if(refocus)popFrom.focus();}
    popFrom=null;return true;
  }
  function initPopover(){
    pop=$('#pop');POP=readJSON('pop-data');IC=POP.__ic||{};
    document.addEventListener('click',function(e){
      var t=e.target.closest('[data-pop]');
      if(t){e.preventDefault();var k=t.getAttribute('data-pop');
        if(popFrom===t&&!pop.hidden){closePop(false);return;}
        openPop(k,t,e.detail===0);return;}
      if(e.target.closest('.pop-x')){closePop(true);return;}
      if(pop&&!pop.hidden&&!e.target.closest('#pop'))closePop(false);
    });
    window.addEventListener('scroll',function(){requestAnimationFrame(place);},{passive:true});
    window.addEventListener('resize',function(){requestAnimationFrame(place);});
  }

  /* =========================== copy to clipboard (toast; fallback modal with the text selected) =========================== */
  var CP={},toastT=0,modalFrom=null;
  function toast(msg){var t=$('#toast');if(!t)return;t.textContent=msg;t.classList.add('show');clearTimeout(toastT);toastT=setTimeout(function(){t.classList.remove('show');},2600);}
  function openModal(text,from){
    var m=$('#copy-modal'),ta=$('#cm-text');if(!m||!ta)return;
    modalFrom=from||document.activeElement;ta.value=text;m.hidden=false;
    setTimeout(function(){ta.focus();ta.select();try{ta.setSelectionRange(0,text.length);}catch(e){}ta.scrollTop=0;ta.scrollLeft=0;},0);
  }
  function closeModal(){var m=$('#copy-modal');if(!m||m.hidden)return false;m.hidden=true;if(modalFrom&&modalFrom.focus)modalFrom.focus();return true;}
  function planText(){
    var lines=[(CP.sample?'SAMPLE DATA · ':'')+"Today's plan · "+CP.date+' · '+CP.company,''],area='',done=0,all=0;
    $$('[data-plan]').forEach(function(cb){
      var a=cb.getAttribute('data-area');if(a!==area){if(area)lines.push('');lines.push(a);area=a;}
      var t=cb.parentNode.querySelector('.tt');all++;if(cb.checked)done++;
      lines.push((cb.checked?'☑ ':'☐ ')+(t?t.textContent.trim():''));
    });
    lines.push('','Done: '+done+' of '+all);
    return {text:lines.join('\n'),toast:"Copied · today's plan · "+done+' of '+all+' done'};
  }
  function copy(key,from){
    var it=key==='plan'?planText():(CP.items||{})[key];if(!it)return;
    function fail(){openModal(it.text,from);}
    try{
      if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(it.text).then(function(){toast(it.toast);},fail);}
      else fail();
    }catch(e){fail();}
  }
  function initCopy(){
    CP=readJSON('copy-data');
    document.addEventListener('click',function(e){var b=e.target.closest('[data-copy]');if(b){e.preventDefault();copy(b.getAttribute('data-copy'),b);}});
    var done=$('#cm-done');if(done)done.addEventListener('click',closeModal);
    var m=$('#copy-modal');if(m)m.addEventListener('click',function(e){if(e.target===m)closeModal();});
  }

  // today's plan: ticks saved per run date; counter + progress bar
  function initPlan(){
    var plan=$('#plan');if(!plan)return;
    var key='inventory-plan-'+(plan.getAttribute('data-run')||''),boxes=$$('[data-plan]',plan),saved={};
    try{saved=JSON.parse(store(key)||'{}')||{};}catch(e){saved={};}
    var out=$('#plan-done'),bar=$('#plan-bar');
    function update(){var n=boxes.filter(function(b){return b.checked;}).length,p=boxes.length?n/boxes.length:0;
      if(out)out.textContent=n;if(bar)bar.style.transform='scaleX('+p.toFixed(3)+')';}
    boxes.forEach(function(b){b.checked=!!saved[b.getAttribute('data-plan')];
      b.addEventListener('change',function(){saved[b.getAttribute('data-plan')]=b.checked;store(key,JSON.stringify(saved));update();});});
    update();
  }

  /* =========================== hero trend chart =========================== */
  /* One SVG path of K points is reused for every view, so switching metric or range MORPHS the shape instead of
     redrawing it. K-1 = 2581 = 29 x 89: a 30-day and a 90-day series both land every data point on a path vertex,
     so the morph ends exactly on the true line. Bars are the same K points traced round each bar. */
  var K=2582,NS='http://www.w3.org/2000/svg';
  function usd(v){var a=Math.abs(v),s=v<0?'-':'';
    if(a>=999950)return s+'$'+(a/1e6).toFixed(1)+'M';if(a>=999.5)return s+'$'+(a/1e3).toFixed(1)+'K';return s+'$'+Math.round(a).toLocaleString('en-US');}
  function usdAxis(v){return v===0?'$0':usd(v).replace('.0K','K').replace('.0M','M');}
  function nice(x){if(x<=0)return 1;var p=Math.pow(10,Math.floor(Math.log(x)/Math.LN10)),f=x/p;
    return (f<=1?1:f<=2?2:f<=2.5?2.5:f<=5?5:10)*p;}
  function dShort(d){return d.toLocaleDateString('en-US',{month:'short',day:'numeric'});}
  function dLong(d){return d.toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'});}
  function day(iso,add){var d=new Date(iso+'T12:00:00');return new Date(d.getTime()+(add||0)*864e5);}

  function initTrend(){
    var box=$('#trend'),D=readJSON('trend-data');if(!box||!D.metrics)return;
    var M=D.metrics,tip=$('#tip'),live=$('#trend-live'),note=$('#trend-note'),title=$('#trend-t'),subt=$('#trend-s');
    var tabs=$$('.kpi[data-metric]'),segs=$$('.seg [data-range]'),panel=$('#trend-panel');
    var st={metric:'sales',range:30,s:null,top:1,P:null,cur:-1},anim=0,W=0,H=0,PL=56,PR=16,PT=14,PB=30;
    function el(n,a,p){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;}
    var svg=el('svg',{'class':'trend-svg','aria-hidden':'true',focusable:'false'});
    var lg=el('linearGradient',{id:'tr-grad',x1:0,y1:0,x2:0,y2:1},el('defs',{},svg));
    el('stop',{offset:'0','class':'tr-stop-0'},lg);el('stop',{offset:'1','class':'tr-stop-1'},lg);
    var gGrid=el('g',{},svg),gX=el('g',{},svg),hl=el('rect',{'class':'tr-bar-hl',rx:6},svg);
    var area=el('path',{'class':'tr-area'},svg),line=el('path',{'class':'tr-line'},svg);
    var xh=el('line',{'class':'tr-xh'},svg),dot=el('circle',{'class':'tr-dot',r:5},svg);
    xh.style.display=dot.style.display='none';
    box.appendChild(svg);
    var ov=document.createElement('div');ov.className='trend-ov';ov.tabIndex=0;ov.setAttribute('role','group');
    ov.setAttribute('aria-roledescription','chart');box.appendChild(ov);

    function dims(){var r=box.getBoundingClientRect();W=Math.max(220,r.width);H=Math.max(140,r.height);
      PL=W<480?46:56;svg.setAttribute('viewBox','0 0 '+W+' '+H);}
    function sy(v,top){return PT+(1-v/top)*(H-PT-PB);}
    function base(){return H-PB;}
    function series(m,range){
      var d=M[m];if(d.kind==='bars')return {kind:'bars',bars:d.bars};if(d.kind==='none'||!d.v)return {kind:'none'};
      var n=d.ranges?Math.min(range,d.v.length):d.v.length,off=d.v.length-n;
      return {kind:'line',vals:d.v.slice(off),daily:d.daily?d.daily.slice(off):null,start:day(d.start,off),cum:!!d.cum};
    }
    function target(s){
      var P=new Array(K),k,top=1,x0=PL,x1=W-PR,y0=base();
      if(s.kind==='line'){var v=s.vals,n=v.length,mx=Math.max.apply(null,v);top=nice(mx/4)*4;s.n=n;
        for(k=0;k<K;k++){var t=k/(K-1)*(n-1),i=Math.floor(t),f=t-i,val=i+1<n?v[i]*(1-f)+v[i+1]*f:v[n-1];
          P[k]=[x0+(n>1?t/(n-1):0)*(x1-x0),sy(val,top)];}
      }else if(s.kind==='bars'){var b=s.bars,nb=b.length,mb=0;b.forEach(function(x){if(x.v>mb)mb=x.v;});top=nice(mb/4)*4;
        var cw=(x1-x0)/nb,bw=Math.min(cw*0.58,140),per=Math.floor(K/nb);k=0;s.geo=[];
        for(var j=0;j<nb;j++){var cx=x0+cw*(j+0.5),xl=cx-bw/2,xr=cx+bw/2,yt=sy(b[j].v,top);s.geo.push({x:xl,w:bw,y:yt,cx:cx});
          P[k++]=[xl,y0];for(var q=1;q<per-1;q++)P[k++]=[xl+(q-1)/(per-3)*bw,yt];P[k++]=[xr,y0];}
        while(k<K)P[k++]=[x1,y0];
      }else{for(k=0;k<K;k++)P[k]=[x0+k/(K-1)*(x1-x0),y0];}
      return {P:P,top:top};
    }
    function pathD(P){var a=['M',P[0][0].toFixed(1),',',P[0][1].toFixed(1)];
      for(var k=1;k<K;k++)a.push('L',P[k][0].toFixed(1),',',P[k][1].toFixed(1));return a.join('');}
    function render(P){var d=pathD(P),y0=base().toFixed(1);line.setAttribute('d',d);
      area.setAttribute('d',d+'L'+P[K-1][0].toFixed(1)+','+y0+'L'+P[0][0].toFixed(1)+','+y0+'Z');}
    function fmtV(m,v){return M[m].fmt==='usd'?usd(v):Math.round(v).toLocaleString('en-US');}
    function swap(g,build){ // ticks cross-fade: the old set fades out, the new one fades in
      var old=[].slice.call(g.childNodes);
      var ng=el('g',{'class':'tk'+(reduce?'':' out')},g);build(ng);
      old.forEach(function(o){if(reduce){g.removeChild(o);return;}o.classList.add('out');setTimeout(function(){if(o.parentNode)g.removeChild(o);},260);});
      if(!reduce)requestAnimationFrame(function(){requestAnimationFrame(function(){ng.classList.remove('out');});});
    }
    function grid(m,top,instant){
      var fmt=M[m].fmt;
      var b=function(g){for(var j=0;j<=4;j++){var y=sy(top*j/4,top);
        el('line',{x1:PL,x2:W-PR,y1:y.toFixed(1),y2:y.toFixed(1),'class':j?'tg-l':'tg-0'},g);
        var t=el('text',{x:PL-10,y:(y+4).toFixed(1),'text-anchor':'end'},g);t.textContent=fmt==='usd'?usdAxis(top*j/4):Math.round(top*j/4).toLocaleString('en-US');}};
      if(instant){gGrid.textContent='';b(el('g',{'class':'tk'},gGrid));}else swap(gGrid,b);
    }
    function xlabels(m,s,instant){
      var b=function(g){
        function lab(x,txt){var a='middle';if(x<PL+24)a='start';else if(x>W-PR-24)a='end';
          var t=el('text',{x:x.toFixed(1),y:H-8,'text-anchor':a},g);t.textContent=txt;}
        if(s.kind==='bars'){s.geo.forEach(function(gg,j){lab(gg.cx,s.bars[j].s);
          var vt=el('text',{x:gg.cx.toFixed(1),y:(gg.y-8).toFixed(1),'text-anchor':'middle','class':'tr-val'},g);vt.textContent=fmtV(m,s.bars[j].v);});return;}
        if(s.kind!=='line')return;
        var n=s.n,x0=PL,x1=W-PR,step=W<480?14:7;
        for(var i=0;i<n;i++){var d=new Date(s.start.getTime()+i*864e5),x=x0+(n>1?i/(n-1):0)*(x1-x0);
          if(n>45){if(d.getDate()===1)lab(x,d.toLocaleDateString('en-US',{month:'short'}));}
          else if(s.cum){if(i%step===0)lab(x,i===0?'Today':dShort(d));}
          else if((n-1-i)%step===0)lab(x,dShort(d));}
      };
      if(instant){gX.textContent='';b(el('g',{'class':'tk'},gX));}else swap(gX,b);
    }
    function texts(m,s){
      var d=M[m];title.textContent=d.t;
      if(s.kind==='line'){var end=new Date(s.start.getTime()+(s.n-1)*864e5);
        subt.textContent=(s.cum?'Next '+s.n+' days':'Daily, last '+s.n+' days')+' · '+dShort(s.start)+' – '+dShort(end);}
      else subt.textContent=s.kind==='bars'?'Value at cost, today':'';
      note.textContent=d.note||'';
      ov.setAttribute('aria-label',d.t+'. '+subt.textContent+'. Use the left and right arrow keys to read each value.');
      segs.forEach(function(b){var r=+b.getAttribute('data-range');
        b.setAttribute('aria-pressed',String(d.ranges?r===st.range:false));
        if(d.ranges){b.removeAttribute('aria-disabled');b.removeAttribute('title');}
        else{b.setAttribute('aria-disabled','true');b.title=d.kind==='bars'?'This view has no time range':'The forecast covers the next 30 days';}});
    }
    function show(m,range,how){
      var s=series(m,range),T=target(s);
      st.metric=m;st.range=range;st.s=s;st.top=T.top;hideX();
      box.classList.toggle('is-bars',s.kind==='bars');
      var instant=how!=='morph';
      grid(m,T.top,instant);xlabels(m,s,instant);texts(m,s);
      cancelAnimationFrame(anim);
      if(how==='morph'&&st.P&&!reduce){
        var from=st.P,to=T.P,cur=new Array(K),t0=0,dur=560;
        for(var k=0;k<K;k++)cur[k]=[from[k][0],from[k][1]];
        var step=function(t){if(!t0)t0=t;var p=Math.min((t-t0)/dur,1),e=p<0.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
          for(var k=0;k<K;k++){cur[k][0]=from[k][0]+(to[k][0]-from[k][0])*e;cur[k][1]=from[k][1]+(to[k][1]-from[k][1])*e;}
          render(cur);st.P=cur;if(p<1)anim=requestAnimationFrame(step);else st.P=to;};
        anim=requestAnimationFrame(step);
      }else{st.P=T.P;render(T.P);
        if(how==='draw'&&canAnimate){ // draw in once on load: the line traces itself, the fill fades in after it
          line.setAttribute('pathLength','1');line.style.strokeDasharray='1';line.style.strokeDashoffset='1';area.style.opacity='0';
          line.getBoundingClientRect();
          line.style.transition='stroke-dashoffset 1.1s cubic-bezier(.4,0,.2,1)';area.style.transition='opacity .6s ease .5s';
          line.style.strokeDashoffset='0';area.style.opacity='1';
          setTimeout(function(){line.removeAttribute('pathLength');line.style.strokeDasharray=line.style.strokeDashoffset=line.style.transition='';
            area.style.transition='';},1250);
        }}
    }
    // crosshair + tooltip (hover, tap, drag, arrow keys)
    function hideX(){xh.style.display=dot.style.display='none';hl.style.opacity='0';if(tip)tip.classList.remove('show');st.cur=-1;}
    function mark(i,announce){
      var s=st.s,m=st.metric,html='',plain='',px,py;if(!s||s.kind==='none')return;
      if(s.kind==='line'){i=Math.max(0,Math.min(s.n-1,i));
        var d=new Date(s.start.getTime()+i*864e5),v=s.vals[i];px=PL+(s.n>1?i/(s.n-1):0)*(W-PL-PR);py=sy(v,st.top);
        xh.setAttribute('x1',px);xh.setAttribute('x2',px);xh.setAttribute('y1',PT);xh.setAttribute('y2',base());
        dot.setAttribute('cx',px);dot.setAttribute('cy',py);xh.style.display=dot.style.display='';hl.style.opacity='0';
        var lbl=(s.cum&&i===0?'Today, ':'')+dLong(d);
        if(s.cum){html='<strong>'+escH(lbl)+'</strong><div class="tv">'+usd(v)+'</div><div>at risk by this day · '+usd(s.daily[i])+' that day</div>';
          plain=lbl+': '+usd(v)+' at risk by this day, '+usd(s.daily[i])+' that day';}
        else{html='<strong>'+escH(lbl)+'</strong><div class="tv">'+fmtV(m,v)+'</div><div>'+(M[m].fmt==='usd'?'sales':'units sold')+'</div>';
          plain=lbl+': '+fmtV(m,v)+(M[m].fmt==='usd'?' sales':' units sold');}
      }else{i=Math.max(0,Math.min(s.bars.length-1,i));var g=s.geo[i],b=s.bars[i],tot=0;s.bars.forEach(function(x){tot+=x.v;});
        hl.setAttribute('x',g.x-4);hl.setAttribute('y',g.y-4);hl.setAttribute('width',g.w+8);hl.setAttribute('height',base()-g.y+4);hl.style.opacity='.14';
        xh.style.display=dot.style.display='none';px=g.cx;py=g.y;
        var pc=tot?Math.round(b.v/tot*100):0;
        html='<strong>'+escH(b.l)+'</strong><div class="tv">'+usd(b.v)+'</div><div>'+pc+'% of stock value</div>';plain=b.l+': '+usd(b.v)+', '+pc+'% of stock value';}
      st.cur=i;
      if(tip){tip.innerHTML=html;tip.classList.add('show');
        var r=box.getBoundingClientRect(),cx=r.left+px,cy=r.top+py,w=tip.offsetWidth,h=tip.offsetHeight,x=cx+14,y=cy-h-14;
        if(x+w>window.innerWidth-8)x=cx-w-14;if(y<88)y=cy+18;tip.style.transform='translate3d('+Math.max(8,x)+'px,'+y+'px,0)';}
      if(announce&&live)live.textContent=plain;
    }
    function idxAt(clientX){var r=box.getBoundingClientRect(),x=clientX-r.left,s=st.s;if(!s)return 0;
      if(s.kind==='bars'){var bi=0,bd=1e9;s.geo.forEach(function(g,j){var dd=Math.abs(g.cx-x);if(dd<bd){bd=dd;bi=j;}});return bi;}
      return Math.round((x-PL)/(W-PL-PR)*(s.n-1));}
    ov.addEventListener('pointermove',function(e){mark(idxAt(e.clientX));});
    ov.addEventListener('pointerdown',function(e){mark(idxAt(e.clientX));});
    ov.addEventListener('pointerleave',function(e){if(e.pointerType!=='touch')hideX();});
    ov.addEventListener('focus',function(){var s=st.s;if(s&&s.kind!=='none')mark(s.kind==='bars'?0:s.n-1,true);});
    ov.addEventListener('blur',hideX);
    ov.addEventListener('keydown',function(e){var s=st.s;if(!s||s.kind==='none')return;
      var last=s.kind==='bars'?s.bars.length-1:s.n-1,i=st.cur<0?last:st.cur,k=e.key;
      if(k==='ArrowLeft')i--;else if(k==='ArrowRight')i++;else if(k==='Home')i=0;else if(k==='End')i=last;
      else if(k==='PageUp')i-=7;else if(k==='PageDown')i+=7;else if(k==='Escape'){hideX();return;}else return;
      e.preventDefault();e.stopPropagation();mark(Math.max(0,Math.min(last,i)),true);});
    document.addEventListener('pointerdown',function(e){if(!e.target.closest('#trend'))hideX();});
    window.addEventListener('scroll',function(){if(st.cur>=0&&document.activeElement!==ov)hideX();},{passive:true});

    // tabs (automatic activation, roving tabindex) and the 30 / 90 day switch
    function select(t,focus){if(t.getAttribute('aria-selected')==='true')return;
      tabs.forEach(function(x){var on=x===t;x.setAttribute('aria-selected',String(on));x.tabIndex=on?0:-1;});
      if(focus)t.focus();panel.setAttribute('aria-labelledby',t.id);show(t.getAttribute('data-metric'),st.range,'morph');}
    tabs.forEach(function(t,i){
      t.addEventListener('click',function(){select(t,false);});
      t.addEventListener('keydown',function(e){var j=i,k=e.key;
        if(k==='ArrowRight'||k==='ArrowDown')j=(i+1)%tabs.length;else if(k==='ArrowLeft'||k==='ArrowUp')j=(i-1+tabs.length)%tabs.length;
        else if(k==='Home')j=0;else if(k==='End')j=tabs.length-1;else return;
        e.preventDefault();select(tabs[j],true);tabs[j].scrollIntoView({block:'nearest',inline:'nearest',behavior:reduce?'auto':'smooth'});});
    });
    segs.forEach(function(b){b.addEventListener('click',function(){
      if(b.getAttribute('aria-disabled')==='true')return;var r=+b.getAttribute('data-range');if(r===st.range)return;
      show(st.metric,r,'morph');});});

    dims();show('sales',30,'draw');box.classList.add('ready');
    if(window.ResizeObserver){var rt=0;new ResizeObserver(function(){cancelAnimationFrame(rt);rt=requestAnimationFrame(function(){
      var w=W,h=H;dims();if(w===W&&h===H)return;show(st.metric,st.range,'instant');});}).observe(box);}
    $$('.kpis [data-count]').forEach(countUp);
  }

  /* =========================== Ctrl/Cmd+K palette: jump to a section, or find a product and open its popover =========================== */
  function initPalette(){
    var dlg=$('#cmdk'),q=$('#cmdk-q'),list=$('#cmdk-list');if(!dlg||!q||!list)return;
    var S=readJSON('search-data'),opts=[],act=0,from=null;
    var mac=/Mac|iPhone|iPad|iPod/.test(navigator.platform||navigator.userAgent||'');
    var kb=$('#kbd-k');if(kb)kb.textContent=mac?'⌘ K':'Ctrl K';
    function norm(s){return String(s||'').toLowerCase();}
    function render(){
      var t=norm(q.value.trim()),html='',n=0;opts=[];
      var secs=(S.sections||[]).filter(function(s){return !t||norm(s.l).indexOf(t)>=0;});
      var prods=(S.products||[]).filter(function(p){return !t||norm(p.sku).indexOf(t)>=0||norm(p.t).indexOf(t)>=0||norm(p.c).indexOf(t)>=0;});
      if(!t)prods=prods.filter(function(p){return p.st&&p.st[0]==='critical';}).slice(0,6);else prods=prods.slice(0,40);
      if(secs.length){html+='<p class="cmdk-g" aria-hidden="true">Sections</p>';
        secs.forEach(function(s){opts.push({type:'sec',id:s.id});
          html+='<div class="cmdk-o" role="option" id="cmdk-o'+n+'" data-i="'+n+'" aria-selected="false"><span class="sec-ic">'+(IC['nav-'+s.id]||'')+'</span>'
            +'<span class="cmdk-t"><b>'+escH(s.l)+'</b><span>Section</span></span><span class="cmdk-go" aria-hidden="true">Jump</span></div>';n++;});}
      if(prods.length){html+='<p class="cmdk-g" aria-hidden="true">'+(t?'Products':'Needs attention')+'</p>';
        prods.forEach(function(p){opts.push({type:'prod',k:p.k});
          html+='<div class="cmdk-o" role="option" id="cmdk-o'+n+'" data-i="'+n+'" aria-selected="false">'
            +'<span class="th sm cw-'+escH(p.cw)+'"><svg viewBox="0 0 48 48" aria-hidden="true"><use href="#'+escH(p.s)+'"/></svg></span>'
            +'<span class="cmdk-t"><b>'+escH(p.t)+'</b><span>'+escH(p.sku)+' · '+escH(p.c)+'</span></span>'+(p.st?chipH(p.st):'')
            +'<span class="cmdk-go" aria-hidden="true">Open</span></div>';n++;});}
      if(!n)html='<p class="cmdk-e">Nothing matches “'+escH(q.value.trim())+'”. Try a SKU, a word from a product name, or a section such as Order.</p>';
      list.innerHTML=html;setAct(0);
    }
    function setAct(i){var os=$$('.cmdk-o',list);if(!os.length){q.removeAttribute('aria-activedescendant');return;}
      act=(i+os.length)%os.length;os.forEach(function(o,j){o.setAttribute('aria-selected',String(j===act));});
      q.setAttribute('aria-activedescendant',os[act].id);os[act].scrollIntoView({block:'nearest'});}
    function anchor(){var a=$('#search-open'),b=$('#search-open-m');return visible(a)?a:(visible(b)?b:document.body);}
    function open(){if(!dlg.hidden)return;closePop(false);from=document.activeElement;dlg.hidden=false;root.classList.add('locked');q.value='';render();q.focus();}
    function close(refocus){if(dlg.hidden)return;dlg.hidden=true;root.classList.remove('locked');if(refocus&&from&&from.focus)from.focus();}
    function choose(i){var o=opts[i];if(!o)return;close(false);
      if(o.type==='sec'){var sec=document.getElementById(o.id);if(!sec)return;
        sec.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'});
        var h=$('h1,h2',sec);if(h){h.tabIndex=-1;try{h.focus({preventScroll:true});}catch(e){h.focus();}}}
      else{var a=anchor();openPop(o.k,a,true);}}
    q.addEventListener('input',render);
    q.addEventListener('keydown',function(e){var k=e.key;
      if(k==='ArrowDown'){e.preventDefault();setAct(act+1);}else if(k==='ArrowUp'){e.preventDefault();setAct(act-1);}
      else if(k==='Enter'){e.preventDefault();choose(act);}else if(k==='Escape'){e.preventDefault();e.stopPropagation();close(true);}
      else if(k==='Tab'){e.preventDefault();}});
    // stopPropagation: the same click must not reach the page's "click outside closes the popover" handler
    list.addEventListener('click',function(e){var o=e.target.closest('.cmdk-o');if(o){e.stopPropagation();choose(+o.getAttribute('data-i'));}});
    list.addEventListener('mousemove',function(e){var o=e.target.closest('.cmdk-o');if(o&&+o.getAttribute('data-i')!==act)setAct(+o.getAttribute('data-i'));});
    dlg.addEventListener('click',function(e){if(e.target===dlg)close(true);});
    $$('#search-open,#search-open-m').forEach(function(b){b.addEventListener('click',open);});
    document.addEventListener('keydown',function(e){if((e.ctrlKey||e.metaKey)&&!e.altKey&&(e.key==='k'||e.key==='K')){e.preventDefault();if(dlg.hidden)open();else close(true);}});
  }

  /* =========================== run-out calendar: full-width view (Esc closes) =========================== */
  var calClose=null;
  function initCal(){
    var b=$('#cal-expand'),card=$('#calcard'),bd=$('#backdrop');if(!b||!card||!bd)return;
    var ph=document.createElement('div'),lbl=$('span',b),isOpen=false;
    function focusables(){return $$('button,[href],[tabindex]:not([tabindex="-1"])',card).filter(visible);}
    function trap(e){if(e.key!=='Tab')return;var f=focusables();if(!f.length)return;var a=f[0],z=f[f.length-1];
      if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus();}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus();}}
    function open(){ph.style.height=card.offsetHeight+'px';card.parentNode.insertBefore(ph,card);
      card.classList.add('is-full');card.setAttribute('role','dialog');card.setAttribute('aria-modal','true');bd.hidden=false;root.classList.add('locked');
      b.setAttribute('aria-expanded','true');b.setAttribute('aria-label','Close the full-width calendar');if(lbl)lbl.textContent='Close';
      card.addEventListener('keydown',trap);isOpen=true;b.focus();}
    function close(){if(!isOpen)return false;card.classList.remove('is-full');card.removeAttribute('role');card.removeAttribute('aria-modal');
      bd.hidden=true;root.classList.remove('locked');if(ph.parentNode)ph.parentNode.removeChild(ph);
      b.setAttribute('aria-expanded','false');b.setAttribute('aria-label','Expand the run-out calendar to full width');if(lbl)lbl.textContent='Expand';
      card.removeEventListener('keydown',trap);isOpen=false;b.focus();return true;}
    calClose=close;
    b.addEventListener('click',function(){if(isOpen)close();else open();});
    bd.addEventListener('click',close);
  }

  // Esc closes the top-most layer only: copy modal, then popover, then the expanded calendar
  function initEsc(){
    document.addEventListener('keydown',function(e){if(e.key!=='Escape')return;
      if(closeModal())return;if(closePop(true))return;if(calClose)calClose();});
  }

  /* =========================== stale-report banner (the run is over 24 hours old) =========================== */
  function initStale(){
    var b=document.body,g=b.getAttribute('data-gen'),el=$('#stale');if(!g||!el)return;
    var t=Date.parse(g);if(isNaN(t))return;var age=Date.now()-t;if(age<=864e5)return;
    var days=Math.floor(age/864e5);
    $('#stale-t').textContent='This report is from '+(b.getAttribute('data-gen-label')||'an earlier day')+'.';
    $('#stale-d').textContent=days>=2?'That is '+days+' days ago, so stock and run-out dates have moved on.':'That is over 24 hours ago.';
    el.hidden=false;
  }

  function init(){
    [initTheme,initSide,initSpy,initJump,initToggles,initPopover,initCopy,initPlan,initPalette,initCal,initEsc,initStale,drawIn,initTrend].forEach(safe);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
