/* Inventory dashboard ("Shipping label") - interaction & basic motion. Owned by the ui-designer agent.
   Runs in <head>: theme + motion flags are set before first paint, the rest waits for the DOM.
   Sandbox-safe: no alert/confirm/window.open/downloads; clipboard and localStorage are wrapped.

   Motion lives in the `Motion` object (exposed as window.InventoryMotion) so the animator agent can extend it.
   The designer layer is CSS-only motion driven by classes:
     Motion.countUp(el)   mono/Archivo numbers count up once
     Motion.hero()        hero paints instantly; its numbers count up, its bars grow, its sparkline draws
     Motion.reveal()      labels slide up 16px and settle (.reveal -> .in); bars grow, lines draw, stamps land
     Motion.fpsGuard()    < 24 FPS for ~2s -> html.lite (turns off three.js and every continuous effect)
   Animator layer (DESIGN.md section 7; Anime.js v3 fetched async from cdnjs the moment this script runs):
     Motion.loadAnime(cb) / whenAnime(ms,cb)   load once; cb(anime) or cb(null) on failure / timeout
     Motion.settle(el,d)  labels slide up 16px and settle with a 1deg rotation correction (Anime.js, else CSS)
     Motion.stamps(scope) .stamp thunks in once per section: scale 1.6 -> 1, overshoot, rotation settles, 180ms, 70ms stagger
     Motion.tape()        [data-motion="tape"]: strips draw across with clip-path, once, when on screen
     Motion.scanLine()    [data-motion="scan"]: one orange scan-line sweep over the cover barcode
     Motion.parallax()    [data-parallax]: hero illustration + box art only, factor <= 0.15, clamped; never text
     Motion.hero3D(host)  three.js kraft box stack in .hero3d on desktop; the inline SVG stays as the fallback
   Visibility rule: every element's visible end state is set by CSS first; Anime.js only animates towards it and a
   watchdog clears its inline styles, so a missing/blocked/broken Anime.js can never leave anything hidden. */
(function(){
  'use strict';
  var root=document.documentElement;
  function mq(q){return window.matchMedia?window.matchMedia(q).matches:false;}
  var reduce=mq('(prefers-reduced-motion: reduce)');
  var THEME_KEY='inventory-dashboard-theme';
  function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);}catch(e){return null;}}

  // Theme: a host-set data-theme wins; otherwise the reader's saved choice; otherwise the OS.
  var saved=store(THEME_KEY);
  if(saved&&!root.hasAttribute('data-theme'))root.setAttribute('data-theme',saved);
  function isDark(){var t=root.getAttribute('data-theme');if(t==='dark')return true;if(t==='light')return false;return mq('(prefers-color-scheme: dark)');}

  var canAnimate=!reduce&&('IntersectionObserver' in window);
  if(canAnimate)root.classList.add('anim');

  function $(s,c){return (c||document).querySelector(s);}
  function $$(s,c){return [].slice.call((c||document).querySelectorAll(s));}
  function readJSON(id){var el=document.getElementById(id);try{return el?JSON.parse(el.textContent):{};}catch(e){return {};}}
  function escH(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}

  /* =========================== MOTION (basic; the animator extends these) =========================== */
  var Motion={
    /* Count a number up from 0 once (~900ms, ease-out). Animates a copy, then restores the exact original text. */
    countUp:function(k){
      if(!canAnimate||k.dataset.counted)return;k.dataset.counted='1';
      var final=k.textContent,m=final.match(/(\d[\d,]*)(\.\d+)?/);if(!m)return;
      var num=parseFloat((m[1]+(m[2]||'')).replace(/,/g,'')),dec=m[2]?m[2].length-1:0;
      var pre=final.slice(0,m.index),post=final.slice(m.index+m[0].length),commas=m[1].indexOf(',')>=0,t0=0;
      function fmt(v){var s=v.toFixed(dec);if(commas){var p=s.split('.');p[0]=Number(p[0]).toLocaleString('en-US');s=p.join('.');}return pre+s+post;}
      k.setAttribute('aria-label',final);
      function step(t){if(!t0)t0=t;var p=Math.min((t-t0)/900,1),e=1-Math.pow(1-p,3);
        if(p<1){k.textContent=fmt(num*e);requestAnimationFrame(step);}else{k.textContent=final;k.removeAttribute('aria-label');}}
      k.textContent=fmt(0);requestAnimationFrame(step);
    },
    /* Hero: text is visible on first paint (no reveal). Its stamps, numbers, bars and sparkline wait at most 300ms
       for Anime.js (already loading since <head>), then play once. Anime.js missing -> the CSS fallback plays. */
    hero:function(){
      var h=$('.hero');if(!h)return;
      Motion.whenAnime(300,function(){requestAnimationFrame(function(){
        h.classList.add('in');
        safe(function(){Motion.stamps(h,120);});safe(function(){$$('[data-count]',h).forEach(Motion.countUp);});
        safe(Motion.tape);safe(Motion.scanLine);});});
    },
    /* Labels below the hero slide up 16px and settle (1deg rotation correction), 60ms apart per batch (capped so a batch
       is done within ~1.2s). Anime.js does the settle when loaded; otherwise the CSS transition on .reveal.in does it. */
    reveal:function(){
      var els=$$('.reveal');
      if(!canAnimate){els.forEach(function(el){el.classList.add('in');});return;}
      function show(el,d){if(el.classList.contains('in'))return;io.unobserve(el);
        try{Motion.settle(el,d);}catch(err){el.classList.add('in');}
        try{Motion.stamps(el,d+140);}catch(err){}
        $$('[data-count]',el).forEach(Motion.countUp);}
      // A sideways-scrolling row (e.g. supplier labels on phones) is one group: cards off to the side never intersect,
      // so they are shown with the first one instead of waiting, blank, for a swipe.
      function rowOf(el){for(var p=el.parentElement;p&&p!==document.body&&p.tagName!=='SECTION';p=p.parentElement){
        var o=getComputedStyle(p).overflowX;if((o==='auto'||o==='scroll')&&p.scrollWidth>p.clientWidth+1)return p;}return null;}
      var io=new IntersectionObserver(function(entries){
        entries.filter(function(e){return e.isIntersecting;})
          .sort(function(a,b){return (a.boundingClientRect.top-b.boundingClientRect.top)||(a.boundingClientRect.left-b.boundingClientRect.left);})
          .forEach(function(e,i){var el=e.target,d=Math.min(i,3)*50;show(el,d);
            var row=rowOf(el);if(row)$$('.reveal',row).forEach(function(x){show(x,d+60);});});
      },{rootMargin:'0px 0px -6% 0px',threshold:0.04});
      els.forEach(function(el){io.observe(el);});
      window.addEventListener('beforeprint',function(){els.forEach(function(el){el.classList.add('in');});});
    },
    /* Show a label: Anime.js slide + settle if it is loaded, else the CSS transition. The element's CSS end state is
       applied FIRST (.in), so it is visible whatever happens to the animation; a watchdog clears any inline leftovers. */
    settle:function(el,d){
      var A=Motion.anime;
      if(!A||root.classList.contains('lite')){el.style.setProperty('--rd',d+'ms');el.classList.add('in');return;}
      el.classList.add('am-run','in');
      el.style.opacity='0';el.style.transform='translateY(16px) rotate(1deg)';
      Motion.run(el,function(done){return A({targets:el,delay:d,
        translateY:{value:[16,0],duration:520,easing:'easeOutCubic'},
        rotate:{value:[1,0],duration:640,easing:'easeOutBack(2.2)'},       // swings ~0.15deg past, then sits square
        opacity:{value:[0,1],duration:200,easing:'linear'},complete:done});},d+900);
    },
    /* Run one Anime.js animation on el; afterwards (or after `guard` ms, whichever first) drop the inline styles so the
       CSS end state rules. Visibility never depends on the animation finishing. */
    run:function(el,make,guard){
      var t=0,clean=function(){clearTimeout(t);el.style.opacity='';el.style.transform='';el.classList.remove('am-run');};
      t=setTimeout(clean,guard);
      try{make(clean);}catch(err){clean();}
    },
    /* If the page renders below 24 FPS for two 1s windows, switch to lite mode (no 3D, no continuous motion). */
    fpsGuard:function(){
      if(reduce||!window.requestAnimationFrame||document.visibilityState==='hidden')return;
      var n=0,t0=0,low=0,windows=0;
      function f(t){if(document.visibilityState==='hidden')return;if(!t0)t0=t;n++;var dt=t-t0;if(dt<1000){requestAnimationFrame(f);return;}
        windows++;if(n/(dt/1000)<24)low++;
        if(low>=2){root.classList.add('lite');return;}
        if(windows<2){n=0;t0=0;requestAnimationFrame(f);}}
      function start(){setTimeout(function(){requestAnimationFrame(f);},1500);}
      if(document.readyState==='complete')start();else window.addEventListener('load',start);
    },

    /* ---------- animator hooks (DESIGN.md section 7). Basic versions only; Anime.js replaces them. ---------- */
    /* Anime.js v3 is fetched once, async, as soon as this script runs in <head> (never blocks paint).
       Motion.anime = the library once loaded and usable, else null. Every caller has a CSS path for null. */
    srcAnime:'https://cdnjs.cloudflare.com/ajax/libs/animejs/3.2.2/anime.min.js',
    anime:null,animeState:'idle',_aq:[],
    loadAnime:function(cb){
      cb=cb||function(){};
      if(!canAnimate||root.classList.contains('lite')){cb(null);return;}
      if(Motion.animeState==='ready'){cb(Motion.anime);return;}
      if(Motion.animeState==='failed'){cb(null);return;}
      Motion._aq.push(cb);if(Motion.animeState==='loading')return;
      Motion.animeState='loading';
      function done(a){a=(a&&typeof a==='function'&&a.stagger)?a:null;Motion.anime=a;Motion.animeState=a?'ready':'failed';
        var q=Motion._aq;Motion._aq=[];q.forEach(function(f){try{f(a);}catch(e){}});}
      if(window.anime){done(window.anime);return;}
      var s=document.createElement('script');s.src=Motion.srcAnime;s.async=true;s.crossOrigin='anonymous';
      s.onload=function(){done(window.anime);};s.onerror=function(){done(null);};
      (document.head||root).appendChild(s);
    },
    /* cb(anime|null) exactly once: when Anime.js is ready or failed, or after `ms`, whichever comes first. */
    whenAnime:function(ms,cb){
      var fired=false;function f(){if(fired)return;fired=true;cb(Motion.anime);}
      setTimeout(f,ms);Motion.loadAnime(f);
    },
    /* Stamps "thunk" in once per section, staggered 70ms: scale 1.6 -> 1 with a slight overshoot and the rotation
       settling onto its resting --rot, 180ms. CSS fallback (no Anime.js): same move as a transition, delayed by --sd. */
    stamps:function(scope,base){
      var list=$$('.stamp',scope).filter(function(s){return !s.dataset.thunk&&s.closest('.reveal,.hero')===scope;});
      if(!list.length)return;base=base||0;
      var A=Motion.anime;
      list.forEach(function(s,i){s.dataset.thunk='1';s.style.setProperty('--sd',(base+i*70)+'ms');});
      if(!A||!canAnimate||root.classList.contains('lite'))return;
      list.forEach(function(s,i){
        var r=parseFloat(getComputedStyle(s).getPropertyValue('--rot'));if(isNaN(r))r=-4;
        s.classList.add('am-run');s.style.opacity='0';s.style.transform='rotate('+(r+7)+'deg) scale(1.6)';
        Motion.run(s,function(done){return A({targets:s,delay:base+i*70,
          rotate:{value:[r+7,r],duration:180,easing:'easeOutBack(1.6)'},
          scale:{value:[1.6,1],duration:180,easing:'easeOutBack(1.8)'},   // lands at ~0.96, then 1: the "thunk"
          opacity:{value:[0,1],duration:50,easing:'linear'},complete:done});},base+i*70+700);
      });
    },
    /* Tape strips draw across with clip-path (CSS transition), each once when it is on screen. */
    tape:function(){
      var ts=$$('[data-motion="tape"]');
      if(!canAnimate){ts.forEach(function(t){t.classList.add('on');});return;}
      var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting||e.target.getClientRects().length===0){
        e.target.classList.add('on');io.unobserve(e.target);}});});
      ts.forEach(function(t){io.observe(t);});
    },
    /* One orange scan-line sweep over the cover barcode: Anime.js measures the real barcode width; CSS keyframe otherwise. */
    scanLine:function(){
      var s=$('[data-motion="scan"]');if(!s||!canAnimate||s.dataset.swept)return;s.dataset.swept='1';
      var A=Motion.anime,w=s.parentNode?s.parentNode.getBoundingClientRect().width:0;
      if(!A||root.classList.contains('lite')||w<10){s.classList.add('go');return;}
      try{A({targets:s,delay:350,translateX:[0,w-3],duration:1000,easing:'easeInOutSine',
        opacity:[{value:1,duration:1},{value:1,duration:880},{value:0,duration:119}],
        complete:function(){s.style.transform='';s.style.opacity='';}});}catch(e){s.classList.add('go');}
    },
    /* Parallax (motion-library recipe 2): only [data-parallax] = hero illustration and box art, factor <= 0.15, clamped
       to data-parallax-max px (default 40). rAF-throttled, transform only, idle while the hero is off-screen, off in lite. */
    parallax:function(){
      var els=$$('[data-parallax]');if(!els.length||!canAnimate)return;
      var hero=$('.hero'),on=true,ticking=false;
      function update(){ticking=false;
        if(root.classList.contains('lite')){els.forEach(function(el){el.style.transform='';});return;}
        var y=window.scrollY||window.pageYOffset||0;
        els.forEach(function(el){if(!el.getClientRects().length)return;
          var f=Math.max(-0.15,Math.min(0.15,parseFloat(el.dataset.parallax)||0)),m=parseFloat(el.dataset.parallaxMax)||40;
          var v=Math.max(-m,Math.min(m,y*f));el.style.transform=v?'translate3d(0,'+v.toFixed(1)+'px,0)':'';});}
      function onScroll(){if(on&&!ticking){ticking=true;requestAnimationFrame(update);}}
      if(hero)new IntersectionObserver(function(es){on=es[es.length-1].isIntersecting;if(on)onScroll();}).observe(hero);
      window.addEventListener('scroll',onScroll,{passive:true});window.addEventListener('resize',onScroll);
      update();
    },

    /* three.js kraft box stack (motion-library recipe 4, re-skinned to kraft / ink edges / orange tape).
       Desktop only (>=1024px, fine pointer, WebGL, not lite, no reduced motion). The SVG fallback stays on every failure path. */
    src3d:'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js',
    hero3D:function(host){
      if(!host)return;
      if(!canAnimate||root.classList.contains('lite')||!mq('(min-width: 1024px) and (pointer: fine)'))return;
      function hasGL(){try{var c=document.createElement('canvas'),g=c.getContext('webgl')||c.getContext('experimental-webgl');
        if(!g)return false;var x=g.getExtension('WEBGL_lose_context');if(x)x.loseContext();return true;}catch(e){return false;}}
      if(!window.WebGLRenderingContext||!hasGL())return;
      function go(){
        if(host.dataset.gl||root.classList.contains('lite')||host.clientWidth<120)return;host.dataset.gl='loading';
        if(window.THREE){build();return;}
        var s=document.createElement('script');s.src=Motion.src3d;s.async=true;s.crossOrigin='anonymous';
        s.onload=build;s.onerror=function(){host.dataset.gl='failed';};
        document.head.appendChild(s);
      }
      function build(){try{
        var T=window.THREE;if(!T||!T.WebGLRenderer){host.dataset.gl='failed';return;}
        var W=Math.max(1,host.clientWidth),H=Math.max(1,host.clientHeight);
        var rd=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'low-power'});
        rd.setPixelRatio(Math.min(window.devicePixelRatio||1,2));rd.setSize(W,H);
        var sc=new T.Scene(),cam=new T.PerspectiveCamera(30,W/H,0.1,100);cam.position.set(0,2.4,7);cam.lookAt(0,0.3,0);
        sc.add(new T.AmbientLight(0xffffff,0.75));var dl=new T.DirectionalLight(0xffffff,0.55);dl.position.set(3,5,4);sc.add(dl);
        var g=new T.Group(),mats=[];
        function tok(v,fb){var c=getComputedStyle(root).getPropertyValue(v).trim();return c||fb;}
        [[-0.55,0,0,1.5,1.22,0.12],[0.98,0,0.42,1.12,0.95,-0.32],[-0.5,1.22,0.04,0.92,0.78,0.55]].forEach(function(b){
          var m=new T.MeshStandardMaterial({flatShading:true,roughness:1,metalness:0}),tm=new T.MeshStandardMaterial({roughness:1,metalness:0}),em=new T.LineBasicMaterial();
          mats.push([m,tm,em]);
          var mesh=new T.Mesh(new T.BoxGeometry(b[3],b[4],b[3]),m);
          mesh.position.set(b[0],b[1]+b[4]/2-0.95,b[2]);mesh.rotation.y=b[5];
          mesh.add(new T.LineSegments(new T.EdgesGeometry(mesh.geometry),em));
          var tape=new T.Mesh(new T.BoxGeometry(b[3]*0.22,0.015,b[3]*1.004),tm);tape.position.y=b[4]/2+0.008;mesh.add(tape);
          g.add(mesh);});
        function paint(){var k=new T.Color(tok('--kraft','#D9C3A0')),o=new T.Color(tok('--orange','#FF5A1F')),i=new T.Color(tok('--ink','#141414'));
          mats.forEach(function(p){p[0].color=k;p[1].color=o;p[2].color=i;});}
        paint();sc.add(g);
        var cv=rd.domElement;cv.setAttribute('aria-hidden','true');cv.className='gl-cv';host.appendChild(cv);
        var mx=0,my=0,run=false,vis=true,raf=0,dead=false;
        // Renders only while the stack is still turning: it rests (0 frames) once it has caught up with the pointer.
        window.addEventListener('pointermove',function(e){mx=e.clientX/window.innerWidth-0.5;my=e.clientY/window.innerHeight-0.5;sync();},{passive:true});
        function stop(){run=false;cancelAnimationFrame(raf);raf=0;}
        function kill(){if(dead)return;dead=true;stop();host.classList.remove('has-gl','gl-in');try{rd.dispose();}catch(e){}if(cv.parentNode)cv.parentNode.removeChild(cv);host.dataset.gl='off';}
        function frame(){raf=0;if(!run)return;
          if(root.classList.contains('lite')){kill();return;}
          var dy=(mx*0.6)-g.rotation.y,dx=(my*0.2)-g.rotation.x;
          g.rotation.y+=dy*0.05;g.rotation.x+=dx*0.05;   // turns gently toward the mouse
          rd.render(sc,cam);
          if(Math.abs(dy)<0.0015&&Math.abs(dx)<0.0015){stop();return;}
          raf=requestAnimationFrame(frame);}
        function sync(){var want=vis&&!document.hidden&&!dead;if(want&&!run){run=true;raf=requestAnimationFrame(frame);}else if(!want&&run)stop();}
        new IntersectionObserver(function(es){vis=es[es.length-1].isIntersecting;sync();}).observe(host);
        document.addEventListener('visibilitychange',sync);
        if(window.ResizeObserver)new ResizeObserver(function(){if(dead)return;var w=Math.max(1,host.clientWidth),h=Math.max(1,host.clientHeight);rd.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();if(!run)rd.render(sc,cam);}).observe(host);
        if(window.MutationObserver)new MutationObserver(function(){paint();if(!run&&!dead)rd.render(sc,cam);}).observe(root,{attributes:true,attributeFilter:['data-theme']});
        // Swap the SVG for the canvas without a double image: the drawing fades out (160ms), then the canvas fades in.
        rd.render(sc,cam);host.dataset.gl='on';host.classList.add('gl-swap');
        setTimeout(function(){if(dead)return;host.classList.add('has-gl');requestAnimationFrame(function(){host.classList.add('gl-in');});},170);
        sync();
      }catch(err){host.dataset.gl='failed';host.classList.remove('has-gl','gl-swap','gl-in');var c2=host.querySelector('canvas');if(c2)c2.parentNode.removeChild(c2);}}
      function later(){var idle=window.requestIdleCallback||function(f){return setTimeout(f,400);};
        idle(function(){var io=new IntersectionObserver(function(es){if(es[es.length-1].isIntersecting){io.disconnect();go();}});io.observe(host);},{timeout:1500});}
      if(document.readyState==='complete')later();else window.addEventListener('load',later);
    }
  };
  window.InventoryMotion=Motion;

  /* =========================== INTERACTION =========================== */
  function initTheme(){
    var b=$('#theme-toggle');if(!b)return;
    function sync(){b.setAttribute('aria-checked',String(isDark()));}
    b.addEventListener('click',function(){var next=isDark()?'light':'dark';root.setAttribute('data-theme',next);store(THEME_KEY,next);sync();});
    if(window.matchMedia){var cs=window.matchMedia('(prefers-color-scheme: dark)');if(cs.addEventListener)cs.addEventListener('change',sync);else if(cs.addListener)cs.addListener(sync);}
    if(window.MutationObserver)new MutationObserver(sync).observe(root,{attributes:true,attributeFilter:['data-theme']});
    sync();
  }

  // Scroll-spy (page order): the last section whose top passed 30% of the viewport; "Today" at the top.
  // Data check has no tab: while it is in view (or the page is at its end) no tab is active and the data chip gets aria-current.
  function initSpy(){
    var links=$$('[data-spy]'),ids=['today','order','runouts','sales','stuck','data'],secs=[],raf=0,chip=$('#dq-chip');
    ids.forEach(function(id){var s=document.getElementById(id);if(s)secs.push(s);});
    function update(){raf=0;var y=window.innerHeight*0.3,cur='today';
      secs.forEach(function(s){if(s.getBoundingClientRect().top<=y)cur=s.id;});
      var d=document.getElementById('data');
      if(d&&window.innerHeight+window.scrollY>=document.documentElement.scrollHeight-4&&d.getBoundingClientRect().top<window.innerHeight)cur='data';
      links.forEach(function(a){if(a.getAttribute('data-spy')===cur)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');});
      if(chip){if(cur==='data')chip.setAttribute('aria-current','true');else chip.removeAttribute('aria-current');}}
    var tmr=0;
    function schedule(){if(!raf)raf=requestAnimationFrame(update);clearTimeout(tmr);tmr=setTimeout(update,150);}
    window.addEventListener('scroll',schedule,{passive:true});
    window.addEventListener('resize',schedule);
    window.addEventListener('load',schedule);
    update();
  }

  // "Review today's orders": scroll to Order and focus the first supplier label.
  function initJump(){
    $$('[data-focus]').forEach(function(a){a.addEventListener('click',function(e){
      var t=document.getElementById(a.getAttribute('data-focus')),sec=$(a.getAttribute('href'));if(!t||!sec)return;
      e.preventDefault();sec.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'});
      try{t.focus({preventScroll:true});}catch(err){t.focus();}
    });});
  }

  // Quiet disclosure toggles: each opens only its own aria-controls panel (polish rule 18).
  function initToggles(){
    document.addEventListener('click',function(e){
      var b=e.target.closest('.tgl');if(!b)return;
      var open=b.getAttribute('aria-expanded')!=='true';b.setAttribute('aria-expanded',String(open));
      var cls=b.getAttribute('data-open-class');
      if(cls){var g=b.closest('[data-pg]');if(g)g.classList.toggle(cls,open);}  // plan groups: reveal the rest of the list (phones)
      else (b.getAttribute('aria-controls')||'').split(/\s+/).forEach(function(id){var p=document.getElementById(id);if(p)p.hidden=!open;});
      var s=b.querySelector('span');if(s)s.textContent=open?b.getAttribute('data-open-label'):b.getAttribute('data-label');
    });
  }

  // ---------- item popover = a hang tag (click/tap/Enter/Space; Esc, outside click and x close it) ----------
  var POP={},IC={},pop=null,popFrom=null;
  function sparkSVG(v){var w=280,h=40,mx=Math.max.apply(null,v)||1,n=v.length;
    var pts=v.map(function(y,i){return (i*w/(n-1)).toFixed(1)+','+(h-3-y/mx*(h-8)).toFixed(1);}).join(' ');
    return '<svg viewBox="0 0 '+w+' '+h+'" preserveAspectRatio="none" aria-hidden="true"><polyline points="'+pts+'" fill="none" stroke="var(--ink)" stroke-width="1.5" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>';}
  function chipH(k){return '<span class="chip '+k[0]+'">'+(IC[k[0]]||'')+escH(k[1])+'</span>';}
  function place(){
    if(!pop||pop.hidden||!popFrom)return;
    if(window.innerWidth<768){pop.style.transform='';return;}
    var r=popFrom.getBoundingClientRect(),w=pop.offsetWidth,h=pop.offsetHeight,vw=window.innerWidth,vh=window.innerHeight;
    var x=Math.min(Math.max(8,r.left+r.width/2-w/2),vw-w-8),y=r.bottom+10;
    if(y+h>vh-8)y=r.top-h-10;
    if(y<64){ // neither below nor above fits: sit beside the trigger, never on top of it
      y=Math.max(64,Math.min(vh-h-8,r.top+r.height/2-h/2));
      x=(r.right+12+w<=vw-8)?r.right+12:Math.max(8,r.left-w-12);
    }
    pop.style.transform='translate3d('+Math.round(x)+'px,'+Math.round(y)+'px,0)';
  }
  function openPop(key,from,viaKey){
    var d=POP[key];if(!d||!pop)return;
    if(popFrom&&popFrom!==from)popFrom.removeAttribute('aria-expanded');
    var head=d.s?'<span class="th cw-'+d.c+'"><svg viewBox="0 0 48 48" aria-hidden="true"><use href="#'+d.s+'"/></svg></span>'
      :'<span class="pop-ic">'+(IC[d.ic]||IC.info||'')+'</span>';
    var html='<i class="hole" aria-hidden="true"></i><button class="pop-x" id="pop-close" type="button" aria-label="Close">'+(IC.x||'×')+'</button>'
      +(d.h?'<p class="pop-strip">'+escH(d.h)+'</p>':'')
      +'<div class="pop-h">'+head+'<div><p class="pop-t" id="pop-t">'+escH(d.t)+'</p>'+(d.k?chipH(d.k):'')+'</div></div>';
    if(d.f&&d.f.length)html+='<dl class="pop-f">'+d.f.slice(0,4).map(function(f){return '<div><dt>'+escH(f[0])+'</dt><dd>'+escH(f[1])+'</dd></div>';}).join('')+'</dl>';
    if(d.sp)html+='<div class="pop-sp"><span>UNITS SOLD PER DAY · LAST 30 DAYS</span>'+sparkSVG(d.sp)+'</div>';
    if(d.n)html+='<p class="pop-n">'+escH(d.n)+'</p>';
    pop.innerHTML=html;pop.hidden=false;popFrom=from;from.setAttribute('aria-expanded','true');
    place();
    if(viaKey){var x=$('.pop-x',pop);if(x)x.focus();}
  }
  function closePop(refocus){
    if(!pop||pop.hidden)return;pop.hidden=true;
    if(popFrom){popFrom.removeAttribute('aria-expanded');if(refocus)popFrom.focus();}
    popFrom=null;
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
    document.addEventListener('keydown',function(e){if(e.key==='Escape'){closeModal();closePop(true);}});
    window.addEventListener('scroll',function(){requestAnimationFrame(place);},{passive:true});
    window.addEventListener('resize',function(){requestAnimationFrame(place);});
  }

  // ---------- copy to clipboard (toast; fallback modal with the text selected) ----------
  var CP={},toastT=0,modalFrom=null;
  function toast(msg){var t=$('#toast');if(!t)return;t.textContent=msg;t.classList.add('show');clearTimeout(toastT);toastT=setTimeout(function(){t.classList.remove('show');},2600);}
  function openModal(text,from){
    var m=$('#copy-modal'),ta=$('#cm-text');if(!m||!ta)return;
    modalFrom=from||document.activeElement;ta.value=text;m.hidden=false;
    setTimeout(function(){ta.focus();ta.select();try{ta.setSelectionRange(0,text.length);}catch(e){}ta.scrollTop=0;ta.scrollLeft=0;},0);
  }
  function closeModal(){var m=$('#copy-modal');if(!m||m.hidden)return;m.hidden=true;if(modalFrom&&modalFrom.focus)modalFrom.focus();}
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

  // ---------- today's plan: ticks saved per run date; counter + ink tally bar ----------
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

  // ---------- sales receipt crosshair (hover, tap, drag, arrow keys) with a label tooltip ----------
  function initTrend(){
    var box=$('#trend'),tip=$('#tip');if(!box||!tip)return;
    var rev=JSON.parse(box.getAttribute('data-rev')),units=JSON.parse(box.getAttribute('data-units')),start=new Date(box.getAttribute('data-start')+'T12:00:00');
    var svg=$('svg',box),ov=$('.overlay',svg),xh=$('.xhair',svg),xd=$('.xdot',svg),pl=$('.line',svg),cur=rev.length-1;
    var pts=pl.getAttribute('points').split(' ').map(function(p){return p.split(',').map(Number);});
    function money(v){return v>=1000?'$'+(v/1000).toFixed(1)+'K':'$'+Math.round(v);}
    function show(cx,cy,i){
      var d=new Date(start.getTime()+i*864e5);
      tip.innerHTML='<strong>'+d.toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'}).toUpperCase()+'</strong><div>'+money(rev[i])+' sales · '+units[i].toLocaleString('en-US')+' units</div>';
      tip.classList.add('show');
      var w=tip.offsetWidth,h=tip.offsetHeight,x=cx+14,y=cy-h-14;
      if(x+w>window.innerWidth-8)x=cx-w-14;if(y<8)y=cy+18;
      tip.style.transform='translate3d('+Math.max(8,x)+'px,'+y+'px,0)';
    }
    function mark(i){cur=i;xh.setAttribute('x1',pts[i][0]);xh.setAttribute('x2',pts[i][0]);xh.style.display='';
      xd.setAttribute('cx',pts[i][0]);xd.setAttribute('cy',pts[i][1]);xd.style.display='';}
    function move(e){var pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;var p=pt.matrixTransform(svg.getScreenCTM().inverse());
      var i=0,b=1e9;pts.forEach(function(q,k){var dd=Math.abs(q[0]-p.x);if(dd<b){b=dd;i=k;}});mark(i);show(e.clientX,e.clientY,i);}
    function hide(){tip.classList.remove('show');xh.style.display='none';xd.style.display='none';}
    ov.addEventListener('pointermove',move);ov.addEventListener('pointerdown',move);
    ov.addEventListener('pointerleave',function(e){if(e.pointerType!=='touch')hide();});
    ov.addEventListener('keydown',function(e){var k=e.key;if(k!=='ArrowLeft'&&k!=='ArrowRight')return;e.preventDefault();
      var i=Math.max(0,Math.min(pts.length-1,cur+(k==='ArrowRight'?1:-1)));mark(i);
      var m=svg.getScreenCTM(),sx=m.a*pts[i][0]+m.e,sy=m.d*pts[i][1]+m.f;show(sx,sy,i);});
    ov.addEventListener('blur',hide);
    document.addEventListener('pointerdown',function(e){if(!e.target.closest('#trend'))hide();});
    window.addEventListener('scroll',hide,{passive:true});
  }

  function safe(f){try{f();return true;}catch(e){return false;}}
  function init(){
    // Motion first: FPS guard, then the reveals. If a reveal step throws, drop .anim so nothing stays hidden.
    safe(Motion.fpsGuard);
    if(!safe(Motion.hero)||!safe(Motion.reveal)){root.classList.remove('anim');$$('.reveal,.hero').forEach(function(el){el.classList.add('in');});}
    safe(Motion.parallax);safe(function(){Motion.hero3D($('.hero3d'));});
    [initTheme,initSpy,initJump,initToggles,initPopover,initCopy,initPlan,initTrend].forEach(safe);
  }
  Motion.loadAnime();   // start the async fetch now (in <head>), so it is usually ready by the hero's first frame
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
