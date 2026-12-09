#!/usr/bin/env python3
"""Build the blog-banner showcase page with a manual layout editor.

Writes show.html (standalone, open in a browser) next to this script.
Optional argv[1]: also write the bare .bshow fragment there (for chat
visualization). The editor's "layout.json" export is consumed by
build_banner.py as pinned placements.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
svg = (ROOT / "banner.svg").read_text()

html = """<div class="bshow">
<style>
.bshow{--bg:#070B16;--panel:#0D1526;--line:#22304E;--ink:#E8EEFB;--dim:#8FA0C4;--gold:#C9A227;--java:#F89820;--py:#FFD43B;--fe:#61DAFB;--ai:#D97757;
background:var(--bg);color:var(--ink);font:14px/1.5 ui-monospace,Menlo,Consolas,monospace;padding:26px 26px 40px;border-radius:14px}
.bshow *{box-sizing:border-box}
.bshow h1{font-size:19px;letter-spacing:2px;margin:0 0 4px}
.bshow .sub{color:var(--dim);font-size:12px;margin:0 0 18px}
.bshow .stage{background:#04060E;border:1px solid var(--line);border-radius:12px;padding:10px;overflow-x:auto}
.bshow .stage svg{display:block;width:100%;min-width:900px;height:auto}
.bshow .ctl{margin-top:16px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px;display:flex;flex-wrap:wrap;gap:12px 18px;align-items:center}
.bshow .ctl label{display:flex;align-items:center;gap:8px;color:var(--dim);font-size:11px;letter-spacing:1px}
.bshow button,.bshow select{background:#16203C;color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:7px 12px;font:12px ui-monospace,Menlo,monospace;cursor:pointer}
.bshow button:hover,.bshow select:hover{border-color:var(--gold);color:var(--gold)}
.bshow button.on{background:var(--gold);color:#0A1226;border-color:var(--gold)}
.bshow button:disabled{opacity:.4;cursor:default}
.bshow input[type=range]{-webkit-appearance:none;appearance:none;width:110px;height:4px;border-radius:2px;background:#22304E;outline:none}
.bshow input[type=range]:disabled{opacity:.35}
.bshow input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;appearance:none;width:13px;height:13px;border-radius:50%;background:var(--gold);border:2px solid #0A1226;cursor:pointer}
.bshow input[type=range]::-moz-range-thumb{width:13px;height:13px;border-radius:50%;background:var(--gold);border:2px solid #0A1226;cursor:pointer}
.bshow input[type=range]::-moz-range-track{height:4px;border-radius:2px;background:#22304E}
.bshow input[type=number]{background:#16203C;color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:6px 8px;font:12px ui-monospace,Menlo,monospace;width:74px}
.bshow .msg{color:var(--py);font-size:12px;min-height:18px;margin-top:10px}
.bshow .ledger{margin-top:22px}
.bshow .ledger h2{font-size:13px;letter-spacing:2px;color:var(--gold);margin:0 0 10px}
.bshow table{width:100%;border-collapse:collapse;font-size:12px}
.bshow td{padding:6px 8px;border-bottom:1px solid #1A2540;color:var(--dim);vertical-align:top}
.bshow td:first-child{color:var(--ink);white-space:nowrap}
.bshow .sw{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:7px}
.bshow .hint{color:var(--dim);font-size:11px;width:100%;letter-spacing:.5px}
.bshow #selkey{color:var(--gold);min-width:96px;display:inline-block}
.bshow #gap{min-width:150px;display:inline-block}
.bshow #gap.bad{color:#FF5D5D}
.bshow.editing .lg{cursor:move}
.bshow .hdl{cursor:nwse-resize}
.bshow ::-webkit-scrollbar{height:9px;width:9px}
.bshow ::-webkit-scrollbar-track{background:#0A1226;border-radius:5px}
.bshow ::-webkit-scrollbar-thumb{background:#2A3758;border-radius:5px}
.bshow ::-webkit-scrollbar-thumb:hover{background:var(--gold)}
</style>
<h1>GENERAL TECH BANNER · JAVA AGENT EDITION</h1>
<p class="sub">2000×400 · starry band + gold circuit edges · 58 vendored logos · hierarchical organic mosaic · AI agents at center · EDIT mode: drag / resize any logo, then export layout.json — build_banner.py pins it on every rebuild</p>
<div class="stage">__SVG__</div>
<div class="ctl">
<label>THEME <select id="th"><option value="night">night</option><option value="dawn">dawn</option></select></label>
<label>STARS <input id="sd" type="range" min="0" max="100" value="100"></label>
<label>CIRCUIT GLOW <input id="gl" type="range" min="0" max="10" value="5"></label>
<label>LOGO SCALE <input id="sc" type="range" min="70" max="130" value="100"></label>
<label>TILT <input id="rt" type="range" min="0" max="20" value="14"></label>
<button id="ed">EDIT layout</button>
<button id="rs">reset view</button>
<button id="ep">export PNG @2x</button>
<button id="dl">download SVG</button>
<button id="cp">copy SVG</button>
</div>
<div class="ctl" id="editbar" style="display:none">
<span id="selkey">no selection</span>
<label>X <input id="ix" type="number" step="1"></label>
<label>Y <input id="iy" type="number" step="1"></label>
<label>SIZE <input id="is" type="number" step="1" min="20" max="260"></label>
<label>ROT <input id="ir" type="number" step="1" min="-45" max="45"></label>
<span id="gap"></span>
<button id="ri">reset icon</button>
<button id="ra">reset all</button>
<button id="un">undo</button>
<button id="lj">download layout.json</button>
<button id="lc">copy layout.json</button>
<span class="hint">drag = move · corner handles = resize · arrows = nudge 1px (shift = 10px) · ctrl/cmd+Z = undo · esc = deselect · red frame = overlap · save the exported layout.json into blog-banner/ and rerun build_banner.py to pin the arrangement</span>
</div>
<div class="msg" id="msg"></div>
<div class="ledger">
<h2>ASSET LEDGER · PINNED SOURCES</h2>
<table>
<tr><td><span class="sw" style="background:#F89820"></span>JAVA · 16</td><td>Java cup, Spring, Spring Boot, IntelliJ IDEA, Maven, Gradle, MySQL, Redis, Kafka, RocketMQ, Elasticsearch, Docker, Kubernetes, gRPC, Tomcat, Jenkins — devicon v2.16.0 originals + simple-icons marks; dark brand fills lifted for night contrast</td></tr>
<tr><td><span class="sw" style="background:#FFD43B"></span>PYTHON · 12</td><td>Python, PyCharm, FastAPI, Django, Flask, Conda (Anaconda mark), PyTorch, TensorFlow, pandas, NumPy, Jupyter, scikit-learn — devicon originals + simple-icons marks; Flask kept on its official white tile</td></tr>
<tr><td><span class="sw" style="background:#61DAFB"></span>FRONTEND · 18</td><td>JavaScript, TypeScript, Vue, React, Node.js, Next.js, Nuxt, Vite, webpack, HTML5, CSS3, Tailwind, Sass, Electron, npm, Bootstrap, Three.js, Astro — devicon originals + simple-icons marks; Three.js wireframe lifted to light stroke for night contrast</td></tr>
<tr><td><span class="sw" style="background:#D97757"></span>AI AGENTS · 12 · CENTER</td><td>Claude, Qoder (official favIcon.svg), Qwen (official repo mark on white tile), Codex/OpenAI, Ollama, Manus (official icon.svg), Hugging Face, MCP, LangChain, Gemini, GitHub Copilot, Perplexity — simple-icons 13.21.0 / 15.6.0 + official assets, seated at band center over a soft radial glow</td></tr>
<tr><td><span class="sw" style="background:#C9A227"></span>PLACEMENT</td><td>hierarchical organic mosaic: five anchored heroes, best-candidate adaptive sizing, grow + settle relaxation, exact rotated-rectangle SAT at a 2.5px gap — then fully hand-tunable: EDIT mode drags/resizes any logo with live nearest-gap and overlap readout, and layout.json pins the manual arrangement in build_banner.py (pinned logos are seeded first and never moved by the packer)</td></tr>
<tr><td><span class="sw" style="background:#22304E"></span>BACKGROUND</td><td>seeded starfield (150), mirrored gold circuit traces with pads at both ends, blurred glow pass — drawn from a fixed RNG order so layout edits never disturb the background</td></tr>
</table>
</div>
<script>
(function(){
var w=document.currentScript.closest('.bshow');
var svg=w.querySelector('.stage svg');
var NS='http://www.w3.org/2000/svg';
var $=function(id){return w.querySelector('#'+id)};
var msg=$('msg'),tmr=null;
function flash(t){msg.textContent=t;clearTimeout(tmr);tmr=setTimeout(function(){msg.textContent=''},2600)}
var LG=[].slice.call(svg.querySelectorAll('.lg'));
var DEF={th:'night',sd:100,gl:5,sc:100,rt:14};
var st=Object.assign({},DEF);
var DARKMONO={kafka:'#3A4358',codex:'#111418',ollama:'#111418',mcp:'#111418',nextjs:'#111418',copilot:'#111418',threejs:'#111418',electron:'#1B7F96',huggingface:'#9A7B00'};
function apply(){
  var dawn=st.th==='dawn';
  var stops=svg.querySelectorAll('#bg stop');
  var cols=dawn?['#F4F7FC','#E9EEF6','#DCE4F0']:['#04060E','#0A1226','#131C38'];
  stops.forEach(function(s,i){s.setAttribute('stop-color',cols[i])});
  svg.querySelectorAll('.st').forEach(function(c){
    c.setAttribute('fill',dawn?'#33406B':'#FFFFFF');
    c.style.display=(+c.dataset.i < st.sd*1.5)?'':'none';
  });
  var gold=dawn?'#A07E1C':'#C9A227';
  ['circuits','cir-glow-layer'].forEach(function(id){
    var g=svg.querySelector('#'+id);
    g.querySelectorAll('path').forEach(function(p){p.setAttribute('stroke',gold)});
    g.querySelectorAll('circle').forEach(function(p){p.setAttribute('fill',gold)});
  });
  svg.querySelector('#cir-glow-layer').setAttribute('opacity',(st.gl/10*0.9).toFixed(2));
  svg.querySelector('#cir-glow feGaussianBlur').setAttribute('stdDeviation',(0.4+st.gl*0.4).toFixed(2));
  svg.querySelector('#hero-halo').setAttribute('opacity',dawn?'0.18':'1');
  LG.forEach(function(g){
    var s=st.sc/100, r=(+g.dataset.rot)*(st.rt/14);
    g.setAttribute('transform','translate('+g.dataset.cx+','+g.dataset.cy+') rotate('+r.toFixed(1)+') scale('+s+') translate('+(-g.dataset.w/2)+','+(-g.dataset.h/2)+')');
    var mono=g.querySelector('svg > g[fill]');
    if(mono && !mono.dataset.night) mono.dataset.night=mono.getAttribute('fill');
    if(mono && DARKMONO[g.dataset.key]) mono.setAttribute('fill',dawn?DARKMONO[g.dataset.key]:mono.dataset.night);
  });
}
function serialize(){
  var c=svg.cloneNode(true);
  var sb=c.querySelector('#selbox'); if(sb) sb.remove();
  c.setAttribute('xmlns',NS);
  c.setAttribute('xmlns:xlink','http://www.w3.org/1999/xlink');
  return new XMLSerializer().serializeToString(c);
}
function download(name,blob){
  var a=document.createElement('a');
  a.href=URL.createObjectURL(blob);a.download=name;a.click();
  setTimeout(function(){URL.revokeObjectURL(a.href)},4000);
}
function copyText(s,okMsg){
  function ok(){flash(okMsg)}
  function fallback(){var t=document.createElement('textarea');t.value=s;document.body.appendChild(t);t.select();try{document.execCommand('copy');ok()}catch(e){flash('copy blocked by browser')}t.remove()}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(s).then(ok,fallback)}else fallback();
}
$('th').onchange=function(){st.th=this.value;apply();flash('theme → '+st.th)};
$('sd').oninput=function(){st.sd=+this.value;apply();flash('stars '+st.sd+'%')};
$('gl').oninput=function(){st.gl=+this.value;apply();flash('circuit glow '+st.gl)};
$('sc').oninput=function(){st.sc=+this.value;apply();flash('logo scale '+st.sc+'%')};
$('rt').oninput=function(){st.rt=+this.value;apply();flash('tilt ±'+st.rt+'°')};
$('rs').onclick=function(){st=Object.assign({},DEF);$('th').value='night';$('sd').value=100;$('gl').value=5;$('sc').value=100;$('rt').value=14;apply();flash('view reset to defaults')};
$('dl').onclick=function(){download('banner.svg',new Blob([serialize()],{type:'image/svg+xml'}));flash('banner.svg downloaded (current state)')};
$('cp').onclick=function(){flash('copying SVG…');var s=serialize();copyText(s,'SVG source copied · '+Math.round(s.length/1024)+' KB')};
$('ep').onclick=function(){
  flash('rasterizing 4000×800…');
  var img=new Image();
  var url=URL.createObjectURL(new Blob([serialize()],{type:'image/svg+xml'}));
  img.onload=function(){
    var cv=document.createElement('canvas');cv.width=4000;cv.height=800;
    cv.getContext('2d').drawImage(img,0,0,4000,800);
    URL.revokeObjectURL(url);
    cv.toBlob(function(b){download('banner@2x.png',b);flash('banner@2x.png exported · 4000×800')},'image/png');
  };
  img.onerror=function(){flash('rasterize failed')};
  img.src=url;
};

/* ---------- manual layout editor ---------- */
var EDIT=false, sel=null, drag=null, undo=[];
var BASE={};
LG.forEach(function(g){var d=g.dataset;BASE[d.key]={cx:+d.cx,cy:+d.cy,rot:+d.rot,size:+d.size}});
var selbox=document.createElementNS(NS,'g');
selbox.id='selbox';selbox.style.display='none';
var frame=document.createElementNS(NS,'rect');
frame.setAttribute('class','frame');frame.setAttribute('fill','none');
frame.setAttribute('stroke','#C9A227');frame.setAttribute('stroke-width','2');
frame.setAttribute('stroke-dasharray','6 4');frame.style.pointerEvents='none';
selbox.appendChild(frame);
var HS=[[-1,-1],[1,-1],[1,1],[-1,1]];
HS.forEach(function(s,i){
  var r=document.createElementNS(NS,'rect');
  r.setAttribute('class','hdl');r.setAttribute('data-i',i);
  r.setAttribute('width','14');r.setAttribute('height','14');
  r.setAttribute('fill','#C9A227');r.setAttribute('stroke','#0A1226');r.setAttribute('stroke-width','1.5');
  selbox.appendChild(r);
});
svg.appendChild(selbox);
function pt(e){var p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;return p.matrixTransform(svg.getScreenCTM().inverse())}
function setGeom(g,o){
  var d=g.dataset;
  ['cx','cy','rot','size'].forEach(function(k){if(o[k]!=null)d[k]=(+o[k]).toFixed(1)});
  var s=+d.size, ww=s*+d.w0, hh=s*+d.h0;
  d.w=ww.toFixed(1);d.h=hh.toFixed(1);
  var inner=g.querySelector('svg');
  inner.setAttribute('width',d.w);inner.setAttribute('height',d.h);
}
function snapshot(){var o={};LG.forEach(function(g){var d=g.dataset;o[d.key]={cx:+d.cx,cy:+d.cy,rot:+d.rot,size:+d.size}});return o}
function pushUndo(){undo.push(snapshot());if(undo.length>100)undo.shift()}
function restore(snap){LG.forEach(function(g){setGeom(g,snap[g.dataset.key])});apply();drawSel();syncInputs();gapReadout()}
function doUndo(){if(!undo.length){flash('nothing to undo');return}restore(undo.pop());flash('undo · '+undo.length+' left')}
function cornersOf(g){
  var d=g.dataset,cx=+d.cx,cy=+d.cy,ww=+d.w/2,hh=+d.h/2;
  var a=(+d.rot)*Math.PI/180,ca=Math.cos(a),sa=Math.sin(a);
  return HS.map(function(s){var dx=s[0]*ww,dy=s[1]*hh;return [cx+dx*ca-dy*sa,cy+dx*sa+dy*ca]});
}
function satHit(a,b){
  var pairs=[[a,b],[b,a]];
  for(var k=0;k<2;k++){var ca=pairs[k][0],cb=pairs[k][1];
    for(var i=0;i<2;i++){
      var ax=ca[(i+1)%4][0]-ca[i][0],ay=ca[(i+1)%4][1]-ca[i][1];
      var pa=ca.map(function(p){return p[0]*ax+p[1]*ay}),pb=cb.map(function(p){return p[0]*ax+p[1]*ay});
      if(Math.max.apply(null,pa)<Math.min.apply(null,pb)||Math.max.apply(null,pb)<Math.min.apply(null,pa))return false;
    }}
  return true;
}
function segSeg(p1,p2,p3,p4){
  function dot(a,b){return a[0]*b[0]+a[1]*b[1]}
  function sub(a,b){return [a[0]-b[0],a[1]-b[1]]}
  var d1=sub(p2,p1),d2=sub(p4,p3),r=sub(p1,p3);
  var a=dot(d1,d1),e=dot(d2,d2),f=dot(d2,r);
  var s,t,eps=1e-9;
  if(a<=eps&&e<=eps)return Math.hypot(r[0],r[1]);
  if(a<=eps){s=0;t=Math.min(1,Math.max(0,f/e))}
  else{var c=dot(d1,r);
    if(e<=eps){t=0;s=Math.min(1,Math.max(0,-c/a))}
    else{var b=dot(d1,d2),den=a*e-b*b;
      s=den>eps?Math.min(1,Math.max(0,(b*f-c*e)/den)):0;
      t=(b*s+f)/e;
      if(t<0){t=0;s=Math.min(1,Math.max(0,-c/a))}
      else if(t>1){t=1;s=Math.min(1,Math.max(0,(b-c)/a))}
    }}
  var q1=[p1[0]+d1[0]*s,p1[1]+d1[1]*s],q2=[p3[0]+d2[0]*t,p3[1]+d2[1]*t];
  return Math.hypot(q1[0]-q2[0],q1[1]-q2[1]);
}
function gapInfo(g){
  var ca=cornersOf(g),best=1e9,over=false;
  for(var k=0;k<LG.length;k++){var o=LG[k];if(o===g)continue;
    var cb=cornersOf(o);
    if(satHit(ca,cb)){over=true;break}
    for(var i=0;i<4;i++)for(var j=0;j<4;j++){
      var dd=segSeg(ca[i],ca[(i+1)%4],cb[j],cb[(j+1)%4]);
      if(dd<best)best=dd;
    }}
  return {gap:best,over:over};
}
function gapReadout(){
  var el=$('gap');
  if(!sel){el.textContent='';el.className='';return}
  var info=gapInfo(sel);
  if(info.over){el.textContent='OVERLAP — adjust';el.className='bad'}
  else{el.textContent='nearest gap '+info.gap.toFixed(1)+'px';el.className=''}
  frame.setAttribute('stroke',info.over?'#FF5D5D':'#C9A227');
}
function drawSel(){
  if(!sel||!EDIT){selbox.style.display='none';return}
  selbox.style.display='';
  var d=sel.dataset,ww=+d.w,hh=+d.h;
  selbox.setAttribute('transform','translate('+d.cx+','+d.cy+') rotate('+d.rot+')');
  frame.setAttribute('x',-ww/2);frame.setAttribute('y',-hh/2);
  frame.setAttribute('width',ww);frame.setAttribute('height',hh);
  [].slice.call(selbox.querySelectorAll('.hdl')).forEach(function(r,i){
    r.setAttribute('x',HS[i][0]*ww/2-7);r.setAttribute('y',HS[i][1]*hh/2-7);
  });
}
function syncInputs(){
  if(!sel){$('selkey').textContent='no selection';['ix','iy','is','ir'].forEach(function(id){$(id).value=''});return}
  var d=sel.dataset;
  $('selkey').textContent=d.key;
  $('ix').value=d.cx;$('iy').value=d.cy;$('is').value=d.size;$('ir').value=d.rot;
}
function select(g){sel=g;drawSel();syncInputs();gapReadout()}
function afterEdit(){apply();drawSel();syncInputs();gapReadout()}
svg.addEventListener('pointerdown',function(e){
  if(!EDIT)return;
  var h=e.target.closest?e.target.closest('.hdl'):null;
  if(h&&sel){
    e.preventDefault();pushUndo();
    var d=sel.dataset,i=+h.dataset.i;
    var a=(+d.rot)*Math.PI/180,ca=Math.cos(a),sa=Math.sin(a);
    var lx=HS[i][0]*(+d.w)/2,ly=HS[i][1]*(+d.h)/2;
    drag={mode:'size',g:sel,size0:+d.size,cx:+d.cx,cy:+d.cy,
          c0:[lx*ca-ly*sa,lx*sa+ly*ca]};
    try{svg.setPointerCapture(e.pointerId)}catch(err){}
    return;
  }
  var g=e.target.closest?e.target.closest('.lg'):null;
  if(g){
    e.preventDefault();select(g);pushUndo();
    var p=pt(e);
    drag={mode:'move',g:g,px:p.x,py:p.y,cx:+g.dataset.cx,cy:+g.dataset.cy};
    try{svg.setPointerCapture(e.pointerId)}catch(err){}
    return;
  }
  select(null);
});
svg.addEventListener('pointermove',function(e){
  if(!drag)return;
  var p=pt(e),g=drag.g;
  if(drag.mode==='move'){
    setGeom(g,{cx:drag.cx+p.x-drag.px,cy:drag.cy+p.y-drag.py});
  }else{
    var vx=p.x-drag.cx,vy=p.y-drag.cy;
    var c=drag.c0,den=c[0]*c[0]+c[1]*c[1];
    var f=(vx*c[0]+vy*c[1])/den;
    var s=Math.min(260,Math.max(20,drag.size0*f));
    setGeom(g,{size:s});
  }
  afterEdit();
});
function endDrag(){if(drag){drag=null;gapReadout()}}
svg.addEventListener('pointerup',endDrag);
svg.addEventListener('pointercancel',endDrag);
['ix','iy','is','ir'].forEach(function(id){
  $(id).onchange=function(){
    if(!sel)return;
    var v=parseFloat(this.value);
    if(isNaN(v)){syncInputs();return}
    pushUndo();
    var o={};o[{ix:'cx',iy:'cy',is:'size',ir:'rot'}[id]]=v;
    setGeom(sel,o);afterEdit();
  };
});
$('ri').onclick=function(){if(!sel){flash('select a logo first');return}pushUndo();setGeom(sel,BASE[sel.dataset.key]);afterEdit();flash(sel.dataset.key+' reset to pinned layout')};
$('ra').onclick=function(){pushUndo();restore(BASE);flash('all logos reset to pinned layout')};
$('un').onclick=doUndo;
function layoutJSON(){
  var o={};LG.forEach(function(g){var d=g.dataset;o[d.key]={cx:+d.cx,cy:+d.cy,rot:+d.rot,size:+d.size}});
  var sorted={};Object.keys(o).sort().forEach(function(k){sorted[k]=o[k]});
  return JSON.stringify(sorted,null,2)+'\\n';
}
$('lj').onclick=function(){download('layout.json',new Blob([layoutJSON()],{type:'application/json'}));flash('layout.json downloaded · save into blog-banner/ and rerun build_banner.py')};
$('lc').onclick=function(){flash('copying layout.json…');copyText(layoutJSON(),'layout.json copied · save into blog-banner/ and rerun build_banner.py')};
$('ed').onclick=function(){
  EDIT=!EDIT;this.classList.toggle('on',EDIT);
  w.classList.toggle('editing',EDIT);
  $('editbar').style.display=EDIT?'':'none';
  if(EDIT){
    st.sc=100;st.rt=14;$('sc').value=100;$('rt').value=14;
    $('sc').disabled=true;$('rt').disabled=true;
  }else{
    $('sc').disabled=false;$('rt').disabled=false;
    select(null);
  }
  apply();drawSel();
  flash(EDIT?'EDIT: drag logos · corner handles resize · arrows nudge · export layout.json to pin':'view mode');
};
document.addEventListener('keydown',function(e){
  if(!EDIT)return;
  if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='z'){e.preventDefault();doUndo();return}
  if(e.key==='Escape'){select(null);return}
  if(!sel)return;
  var step=e.shiftKey?10:1,dx=0,dy=0;
  if(e.key==='ArrowLeft')dx=-step;
  else if(e.key==='ArrowRight')dx=step;
  else if(e.key==='ArrowUp')dy=-step;
  else if(e.key==='ArrowDown')dy=step;
  else return;
  e.preventDefault();pushUndo();
  setGeom(sel,{cx:+sel.dataset.cx+dx,cy:+sel.dataset.cy+dy});
  afterEdit();
});
apply();
})();
</script>
</div>"""

html = html.replace("__SVG__", svg)
page = ('<!doctype html><html><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>blog banner · layout editor</title>'
        '<style>body{margin:0;background:#070B16}</style></head><body>'
        + html + '</body></html>')
out = ROOT / "show.html"
out.write_text(page)
print("written", out, out.stat().st_size)
if len(sys.argv) > 1:
    frag = pathlib.Path(sys.argv[1])
    frag.parent.mkdir(parents=True, exist_ok=True)
    frag.write_text(html)
    print("fragment", frag, frag.stat().st_size)