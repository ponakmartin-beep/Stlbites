"""Build the GitHub Pages version of STL Bites from the source file.
Usage (from the repo root): python3 tools/build_site.py src/stl-bites.html .
Writes index.html and bumps the cache VERSION in sw.js.
Adds: real map (MapLibre + OpenFreeMap) with icons and downtown groups, GPS,
app icon links, manifest and offline service worker registration."""
import re,sys,os
src,out=sys.argv[1],sys.argv[2]
s=open(src).read()
def rep(a,b,cnt=1):
    global s
    assert a in s,"missing: "+a[:100]
    s=s.replace(a,b,cnt)
# ---- page skeleton ----
s=re.sub(r'<meta name="claude:[^>]*>\n?','',s)
he=s.index('</style>')+len('</style>');head,body=s[:he],s[he:]
head=head.replace('<title>STL Bites</title>','''<meta charset="utf-8">
<title>STL Bites</title>
<meta name="description" content="Find and explore food in St. Louis and 60 miles around it: trucks, family shops, bakeries, sweets and drinks.">
<meta name="theme-color" content="#18191C">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="STL Bites">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="stylesheet" href="https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.css">''',1)
head=head.replace('</style>','''[hidden]{display:none!important}img{max-width:100%}
#ml{width:100%;height:min(70vh,560px)}
.maplibregl-ctrl-attrib{font-size:11px}
.maplibregl-ctrl-group{background:var(--card)!important}.maplibregl-ctrl-group button .maplibregl-ctrl-icon{filter:invert(1)}
.maplibregl-ctrl-attrib.maplibregl-compact{background:rgba(36,38,42,.9)!important;color:var(--mut)}.maplibregl-ctrl-attrib a{color:var(--mut)!important}
body{padding-left:env(safe-area-inset-left,0px);padding-right:env(safe-area-inset-right,0px)}
</style>''')
s='<!doctype html>\n<html lang="en">\n<head>\n'+head+'\n</head>\n<body>'+body.replace('<script>\n','<script src="https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl.js"></script>\n<script>\n',1)+'''
<script>if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("sw.js").catch(()=>{}))</script>
</body>
</html>
'''
# ---- GPS location: now built into the app itself ----
# ---- real map ----
ML_JS=r'''
const GL=(()=>{try{const c=document.createElement("canvas");return !!(window.maplibregl&&(c.getContext("webgl2")||c.getContext("webgl")))}catch(e){return false}})();
let ML=null,MLD=null,VL="",MLfb=0,ZT=12;
const unpr=(x,y)=>[x/KX+O.ln,O.la-y/KY];
const mW=()=>(MLD&&MLD.clientWidth)||360;
const w2z=(w,lat)=>Math.min(18,Math.max(5,Math.log2(156543.03*Math.cos(lat*Math.PI/180)*mW()/(w*1609.34))));
const z2w=(z,lat)=>156543.03*Math.cos(lat*Math.PI/180)*mW()/(Math.pow(2,z)*1609.34);
const onML=()=>!!(ML&&$("#mlslot"));
const PR=2;
function cimg(sz,draw){const c=document.createElement("canvas");c.width=c.height=sz*PR;const x=c.getContext("2d");x.scale(PR,PR);draw(x,sz);return x.getImageData(0,0,sz*PR,sz*PR)}
function iconImg(cg){return cimg(28,(x,s)=>{const m=s/2;x.beginPath();x.arc(m,m,12.5,0,7);x.fillStyle=CCOL[cg];x.fill();x.lineWidth=1.8;x.strokeStyle="#121417";x.stroke();
x.save();x.translate(m,m);x.scale(.68,.68);x.lineWidth=2.1/.68*.68*1.45;x.lineCap="round";x.lineJoin="round";x.strokeStyle="#121417";x.fillStyle="#121417";x.stroke(new Path2D(GLY[cg][0]));if(GLY[cg][1])x.fill(new Path2D(GLY[cg][1]));if(cg=="t")x.fill(new Path2D(WHEELS));x.restore()})}
function stopImg(){return cimg(26,(x,s)=>{const m=s/2;x.translate(m,m);x.rotate(Math.PI/4);x.beginPath();x.roundRect?x.roundRect(-8,-8,16,16,3):x.rect(-8,-8,16,16);x.fillStyle="#FF4B4B";x.fill();x.lineWidth=2;x.strokeStyle="#fff";x.stroke()})}
function grpImg(n){const r=n>9?17:15,sz=(r+7)*2;return cimg(sz,(x,s)=>{const m=s/2;x.beginPath();x.arc(m,m,r+5,0,7);x.fillStyle="rgba(243,244,246,.22)";x.fill();x.beginPath();x.arc(m,m,r,0,7);x.fillStyle="#F3F4F6";x.fill();x.lineWidth=2;x.strokeStyle="#121417";x.stroke();
x.fillStyle="#121417";x.font="800 14px system-ui,-apple-system,Segoe UI,Roboto,sans-serif";x.textAlign="center";x.textBaseline="middle";x.fillText(String(n),m,m+.5)})}
function mlMount(){const slot=$("#mlslot");if(!slot)return;
if(!MLD){MLD=document.createElement("div");MLD.id="ml";slot.appendChild(MLD);const c=unpr(V.x,V.y);ZT=w2z(GW,38.63);
ML=new maplibregl.Map({container:MLD,style:"https://tiles.openfreemap.org/styles/dark",center:c,zoom:w2z(V.w,c[1]),attributionControl:{compact:true},dragRotate:false,pitchWithRotate:false});
ML.touchZoomRotate.disableRotation();ML.addControl(new maplibregl.NavigationControl({showCompass:false}),"top-right");
const fb=()=>{if(!MLfb){MLfb=1;ML.setStyle("https://tiles.openfreemap.org/styles/liberty")}};
const tm=setTimeout(()=>{if(!ML.isStyleLoaded())fb()},8000);
ML.on("error",()=>{if(!ML.isStyleLoaded()&&!ML.getSource("places"))fb()});
ML.on("style.load",()=>{clearTimeout(tm);mlLayers()});
ML.on("styleimagemissing",e=>{const id=e.id;if(/^grp-\d+$/.test(id)&&!ML.hasImage(id))ML.addImage(id,grpImg(+id.slice(4)),{pixelRatio:PR})});
ML.on("moveend",()=>{const c=ML.getCenter(),p=pr(c.lat,c.lng);V={x:p[0],y:p[1],w:z2w(ML.getZoom(),c.lat)};VL=JSON.stringify(V);nearList()});
const HL=["grp","places-i","places-g","stops-c"];
ML.on("click",e=>{const b=[[e.point.x-14,e.point.y-14],[e.point.x+14,e.point.y+14]];const L2=HL.filter(l=>ML.getLayer(l));if(!L2.length)return;
const F=ML.queryRenderedFeatures(b,{layers:L2});const g=F.find(x=>x.layer.id=="grp");
if(g){const q=g.properties;flyTo({x:q.x,y:q.y,w:Math.min(GW-1,Math.max(2.4,q.sp*2.6+1.2))},600);return}
const seen=new Set(),f=F.map(x=>x.layer.id=="stops-c"?{t:"s",i:x.properties.i}:{t:"p",id:x.properties.id}).filter(q=>{const k=q.t+(q.id??q.i);if(seen.has(k))return false;seen.add(k);return true});
if(!f.length)return;S.sel=f.length>1&&ML.getZoom()<17?{t:"m",l:f.slice(0,12)}:f[0];if(S.sel.t=="p"){const id=S.sel.id;S.sel=null;goPlace(id);return}mlSync();detail();const m=$("#mdet");if(m)m.scrollIntoView({block:"nearest",behavior:RM.matches?"auto":"smooth"})});
HL.forEach(l=>{ML.on("mouseenter",l,()=>ML.getCanvas().style.cursor="pointer");ML.on("mouseleave",l,()=>ML.getCanvas().style.cursor="")});
VL=JSON.stringify(V)}
else{slot.appendChild(MLD);ML.resize();if(JSON.stringify(V)!==VL){const c=unpr(V.x,V.y);ML.jumpTo({center:c,zoom:w2z(V.w,c[1])});VL=JSON.stringify(V)}}}
const FC=f=>({type:"FeatureCollection",features:f});
const PT=(ln,la,pp)=>({type:"Feature",geometry:{type:"Point",coordinates:[ln,la]},properties:pp});
function mlLayers(){const e=FC([]);["places","stops","sel","home","groups"].forEach(n=>{if(!ML.getSource(n))ML.addSource(n,{type:"geojson",data:e})});
["r","t","w","c"].forEach(c=>{if(!ML.hasImage("i-"+c))ML.addImage("i-"+c,iconImg(c),{pixelRatio:PR})});if(!ML.hasImage("stop"))ML.addImage("stop",stopImg(),{pixelRatio:PR});
const add=l=>{if(!ML.getLayer(l.id))ML.addLayer(l)};
const sym=(id,filter,extra)=>Object.assign({id,type:"symbol",source:"places",filter,layout:{"icon-image":["concat","i-",["get","c"]],"icon-size":["interpolate",["linear"],["zoom"],8,.5,11,.75,13,1],"icon-allow-overlap":true,"icon-ignore-placement":true,
"text-field":["step",["zoom"],"",13,["get","n"]],"text-font":["Noto Sans Regular"],"text-size":12,"text-offset":[0,1.35],"text-anchor":"top","text-optional":true,"text-max-width":9},paint:{"text-color":"#F3F4F6","text-halo-color":"#18191C","text-halo-width":1.6}},extra||{});
add({id:"home-c",type:"circle",source:"home",paint:{"circle-radius":9,"circle-color":"#2A7DE1","circle-stroke-color":"#fff","circle-stroke-width":3}});
add({id:"sel-c",type:"circle",source:"sel",paint:{"circle-radius":19,"circle-color":"rgba(255,75,75,.18)","circle-stroke-color":"#FF4B4B","circle-stroke-width":3}});
add(sym("places-i",["==",["get","g"],0]));
add(sym("places-g",["==",["get","g"],1],{minzoom:ZT}));
add({id:"stops-c",type:"symbol",source:"stops",layout:{"icon-image":"stop","icon-size":["interpolate",["linear"],["zoom"],8,.75,13,1],"icon-allow-overlap":true,"icon-ignore-placement":true,
"text-field":["step",["zoom"],"",12,["get","n"]],"text-font":["Noto Sans Regular"],"text-size":12,"text-offset":[0,1.2],"text-anchor":"top","text-optional":true,"text-max-width":9},paint:{"text-color":"#FFB3B3","text-halo-color":"#18191C","text-halo-width":1.6}});
add({id:"grp",type:"symbol",source:"groups",maxzoom:ZT,layout:{"icon-image":["concat","grp-",["to-string",["get","n"]]],"icon-allow-overlap":true,"icon-ignore-placement":true}});
mlSync()}
function mlSync(){if(!ML||!ML.getSource("places"))return;const s=S.sel||{};
const vis=S.lp?D.filter(x=>x.la!=null&&ok(x)):[],gr=dtGroups(vis.filter(x=>!(s.t=="p"&&s.id==x.id)));
ML.getSource("places").setData(FC(vis.map(x=>PT(x.ln,x.la,{id:x.id,n:x.n,c:CAT(x),g:gr.used.has(x.id)?1:0}))));
ML.getSource("groups").setData(FC(gr.G.map(g=>{const c=unpr(g.x,g.y);return PT(c[0],c[1],{n:g.ids.length,x:g.x,y:g.y,sp:g.sp})})));
const seen=new Set();ML.getSource("stops").setData(FC(S.ls?UP.filter(u=>{const k=u.la+","+u.ln;if(seen.has(k))return false;seen.add(k);return true}).map(u=>PT(u.ln,u.la,{i:u.i,n:u.pl})):[]));
let sp=[];if(s.t=="p"){const d=D.find(x=>x.id==s.id);if(d&&d.la!=null)sp=[PT(d.ln,d.la,{})]}else if(s.t=="s"&&STOPS[s.i])sp=[PT(STOPS[s.i][6],STOPS[s.i][5],{})];
ML.getSource("sel").setData(FC(sp));ML.getSource("home").setData(FC(HOME?[PT(HOME.ln,HOME.la,{})]:[]))}
'''
rep('const GW=9;','const GW=9;'+ML_JS)
rep('<div class="mapc"><svg id="mp" role="img" aria-label="Map of food places and truck stops around St. Louis"></svg><div class="mbt"><button aria-label="Zoom in" onclick="zm(1/1.8)">+</button><button aria-label="Zoom out" onclick="zm(1.8)">−</button></div></div>',
 '${GL?`<div class="mapc" id="mlslot"></div>`:`<div class="mapc"><svg id="mp" role="img" aria-label="Map of food places and truck stops around St. Louis"></svg><div class="mbt"><button aria-label="Zoom in" onclick="zm(1/1.8)">+</button><button aria-label="Zoom out" onclick="zm(1.8)">−</button></div></div>`}')
rep(' Rivers, highways and main roads are drawn from their real routes but simplified; places and ZIPs are approximate.</p>','${GL?" Zoom in to see names. Pins are close to each place but may be off by a block or two.":" Rivers, highways and main roads are drawn from their real routes but simplified; places and ZIPs are approximate."}</p>')
rep('function drawMap(){\n','function drawMap(){\nif(onML()){mlSync();nearList();return}\n')
rep('function flyTo(t,ms){','function flyTo(t,ms){if(onML()){mlSync();const c=unpr(t.x,t.y);ML.flyTo({center:c,zoom:w2z(t.w,c[1]),duration:RM.matches?0:(ms||0)});return}')
rep('function bindMap(){\n','function bindMap(){\nif(GL&&$("#mlslot")){mlMount();return}\n')
os.makedirs(out,exist_ok=True)
open(os.path.join(out,'index.html'),'w').write(s)
print('built',len(s))

# Bump the service worker cache version so phones pick up the new build.
import hashlib
sw=os.path.join(out,'sw.js')
if os.path.exists(sw):
    h=hashlib.sha1(s.encode()).hexdigest()[:10]
    t=open(sw).read()
    t2=re.sub(r'const VERSION = "stl-bites-[^"]*"','const VERSION = "stl-bites-%s"'%h,t)
    open(sw,'w').write(t2)
    print('sw.js VERSION ->','stl-bites-'+h)
