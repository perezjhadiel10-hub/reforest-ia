# REFOREST-IA | Panel demostrativo con datos 100% inventados
# Python 3.9+. Sin sensores reales, datasets externos ni librerias adicionales.
# Ejecutar: python reforest_ia.py | Abrir: http://127.0.0.1:8000

from http.server import BaseHTTPRequestHandler, HTTPServer
import json, math, random, os
from datetime import datetime

HOST, PORT = '0.0.0.0', int(os.environ.get('PORT', '8000'))
rng = random.Random()
HISTORIAL = []
PERFILES = [
    ('Condicion humeda', 68, 21, 6.1),
    ('Condicion intermedia', 43, 25, 6.8),
    ('Condicion seca', 19, 30, 7.5)
]

def crear_entrenamiento_sintetico():
    r = random.Random(2026)
    filas = []
    for clase, h, t, p in PERFILES:
        for _ in range(60):
            filas.append({'humedad': round(max(1,min(99,r.gauss(h,9))),1),
                          'temperatura': round(r.gauss(t,2.8),1),
                          'ph': round(max(0,min(14,r.gauss(p,.5))),2),
                          'categoria': clase})
    return filas

ENTRENAMIENTO = crear_entrenamiento_sintetico()

def clasificar(m):
    rangos = {c: max(f[c] for f in ENTRENAMIENTO)-min(f[c] for f in ENTRENAMIENTO) or 1
              for c in ('humedad','temperatura','ph')}
    ds = []
    for f in ENTRENAMIENTO:
        d = math.sqrt(sum(((m[c]-f[c])/rangos[c])**2 for c in rangos))
        ds.append((d,f['categoria']))
    votos = {}
    for d,c in sorted(ds)[:5]: votos[c] = votos.get(c,0)+1/(d+0.0001)
    total = sum(votos.values()) or 1
    probs = {c:round(v/total*100,1) for c,v in sorted(votos.items(),key=lambda x:x[1],reverse=True)}
    return max(probs,key=probs.get), probs

def validar(d):
    try: m = {k:float(d[k]) for k in ('humedad','temperatura','ph')}
    except Exception: raise ValueError('Introduce valores numericos validos.')
    if not 0 <= m['humedad'] <= 100: raise ValueError('Humedad: rango de 0 a 100%.')
    if not -20 <= m['temperatura'] <= 80: raise ValueError('Temperatura: rango de -20 a 80 C.')
    if not 0 <= m['ph'] <= 14: raise ValueError('pH: rango de 0 a 14.')
    return m

def generar_muestra():
    return {'humedad':round(rng.uniform(12,86),1),
            'temperatura':round(rng.uniform(16,36),1),
            'ph':round(rng.uniform(4.5,8.8),2)}

def analizar(m, automatico=True):
    clase, probs = clasificar(m)
    alertas = []
    if m['humedad'] < 25: alertas.append({'nivel':'Alerta','mensaje':'Humedad baja: revisar disponibilidad de agua en la zona simulada.'})
    elif m['humedad'] > 75: alertas.append({'nivel':'Aviso','mensaje':'Humedad elevada: observar posible exceso de agua.'})
    if m['temperatura'] > 32: alertas.append({'nivel':'Alerta','mensaje':'Temperatura elevada: vigilar condiciones de calor.'})
    if m['ph'] < 5.5: alertas.append({'nivel':'Aviso','mensaje':'pH acido en la muestra simulada.'})
    elif m['ph'] > 8: alertas.append({'nivel':'Aviso','mensaje':'pH alcalino en la muestra simulada.'})
    if not alertas: alertas.append({'nivel':'Normal','mensaje':'Sin alertas segun los rangos de demostracion.'})
    res = {'id':len(HISTORIAL)+1,'hora':datetime.now().strftime('%H:%M:%S'),
           'muestra':m,'categoria':clase,'probabilidades':probs,
           'confianza':probs[clase],'alertas':alertas,'automatico':automatico}
    HISTORIAL.insert(0,res)
    del HISTORIAL[100:]
    return res

HTML = r'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>REFOREST-IA | Inteligencia ambiental</title>
<style>
:root{--bg:#f3f6f3;--card:#fff;--ink:#182a20;--muted:#758278;--green:#176b45;--green2:#e7f3eb;--line:#e4ebe5;--red:#fff0ed;--amber:#fff5df;--shadow:0 8px 28px rgba(25,55,35,.055)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Inter,Segoe UI,Arial,sans-serif}
header{background:linear-gradient(115deg,#103b29,#176b45 68%,#34865b);color:white;padding:23px max(20px,calc((100% - 1260px)/2))}
.top{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}.brand{display:flex;align-items:center;gap:13px}.logo{width:49px;height:49px;border-radius:15px;background:#ffffff20;display:grid;place-items:center;font-size:27px}
h1{margin:0;font-size:27px;letter-spacing:.5px}.subtitle{font-size:12px;color:#d6ecde}.status{border:1px solid #ffffff55;background:#ffffff18;border-radius:30px;padding:8px 13px;font-size:11px;letter-spacing:.5px}
.wrap{max-width:1260px;margin:23px auto;padding:0 20px 40px}.intro,.panel,.kpi{background:#fff;border:1px solid var(--line);border-radius:15px;box-shadow:var(--shadow)}
.intro{padding:16px 19px;margin-bottom:16px}.intro h2{margin:0 0 4px;font-size:16px}.intro p{margin:0;color:var(--muted);font-size:13px}.demo-note{margin-top:10px;padding:9px 12px;border-radius:9px;background:var(--amber);color:#73551b;font-size:11px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:15px 0}.kpi{padding:14px 16px}.kpi-top{display:flex;align-items:center;justify-content:space-between;color:var(--muted);font-size:11px}.kpi strong{display:block;font-size:25px;margin-top:5px;color:var(--green)}.kpi small{font-size:11px;color:var(--muted)}.kpi-icon{width:30px;height:30px;border-radius:9px;background:var(--green2);display:grid;place-items:center;font-size:16px}
.layout{display:grid;grid-template-columns:1.1fr .9fr;gap:15px}.panel{padding:17px}.panel h3{font-size:14px;margin:0 0 4px}.hint{color:var(--muted);font-size:11px;margin:0 0 13px}.fields{display:grid;grid-template-columns:repeat(3,1fr);gap:9px}label{display:block;font-size:10px;font-weight:800;color:#647269;letter-spacing:.5px;margin-bottom:5px}input{width:100%;padding:10px;border:1px solid #dce5dd;border-radius:9px;background:#fbfdfb;color:var(--ink);font:inherit}
button{border:0;border-radius:9px;background:var(--green);color:white;padding:10px 14px;font-weight:700;font-size:12px;cursor:pointer;margin:9px 6px 0 0}button:hover{filter:brightness(.94)}button.secondary{background:#eaf3ec;color:#24583b}button.dark{background:#263d30}
.result{margin-top:13px;padding:13px;background:#f5faf6;border:1px solid #dcebe0;border-radius:11px;min-height:80px}.result-title{font-size:10px;color:var(--muted);font-weight:800;letter-spacing:.6px}.big{font-size:21px;color:var(--green);font-weight:800}.prob{margin:8px 0}.prob-head{display:flex;justify-content:space-between;font-size:11px}.bar{height:7px;background:#e7eee8;border-radius:20px;overflow:hidden;margin-top:4px}.fill{height:100%;background:#319466;border-radius:20px}
.chart-wrap{position:relative;width:100%;height:210px}.chart-wrap canvas{width:100%;height:100%}.chart-legend{display:flex;gap:13px;flex-wrap:wrap;font-size:10px;color:var(--muted);margin-top:4px}.dot{display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:4px}.full{grid-column:1/-1}.chart-grid{display:grid;grid-template-columns:1fr 1fr;gap:15px}
.alert-list{display:grid;grid-template-columns:1fr 1fr;gap:8px}.alert{padding:10px 11px;border-radius:9px;background:var(--green2);font-size:11px;color:#24583b}.alert.Alerta{background:var(--red);color:#8b382d}.alert.Aviso{background:var(--amber);color:#73551b}
table{width:100%;border-collapse:collapse;font-size:11px}td,th{text-align:left;padding:9px 7px;border-bottom:1px solid var(--line);white-space:nowrap}th{font-size:9px;text-transform:uppercase;color:var(--muted);letter-spacing:.5px}.badge{display:inline-block;padding:3px 7px;border-radius:20px;background:#edf4ee;color:#356148;font-size:10px}.empty{text-align:center;padding:22px;color:var(--muted);font-size:12px}footer{text-align:center;padding:22px;color:#89958c;font-size:10px}
@media(max-width:850px){.layout{grid-template-columns:1fr}.kpis{grid-template-columns:repeat(2,1fr)}.chart-grid{grid-template-columns:1fr}}@media(max-width:560px){.fields{grid-template-columns:1fr}.alert-list{grid-template-columns:1fr}.wrap{padding:0 12px 30px}header{padding:18px}}
</style></head><body>
<header><div class="top"><div class="brand"><div class="logo">🌳</div><div><h1>REFOREST-IA</h1><div class="subtitle">Sistema inteligente de monitoreo y analisis de suelo</div></div></div><div class="status">● SISTEMA ACTIVO &nbsp;|&nbsp; SIMULACION EN VIVO</div></div></header>
<main class="wrap">
<section class="intro"><h2>Panel central de inteligencia ambiental</h2><p>La IA analiza humedad, temperatura y pH para reconocer patrones, clasificar muestras y generar alertas orientativas para el estudio de zonas de reforestacion.</p><div class="demo-note"><b>Prototipo demostrativo:</b> no hay sensores conectados. Todas las lecturas, perfiles, resultados y alertas son generados artificialmente por el programa. No representan mediciones reales ni determinan la aptitud real de un terreno.</div></section>
<section class="kpis"><div class="kpi"><div class="kpi-top">MUESTRAS ANALIZADAS <span class="kpi-icon">🧪</span></div><strong id="kTotal">0</strong><small>Durante esta sesion</small></div><div class="kpi"><div class="kpi-top">HUMEDAD PROMEDIO <span class="kpi-icon">💧</span></div><strong id="kHum">—</strong><small>Porcentaje simulado</small></div><div class="kpi"><div class="kpi-top">TEMPERATURA MEDIA <span class="kpi-icon">🌡️</span></div><strong id="kTemp">—</strong><small>Grados Celsius</small></div><div class="kpi"><div class="kpi-top">ALERTAS GENERADAS <span class="kpi-icon">🔔</span></div><strong id="kAlert">0</strong><small>Alertas de demostracion</small></div></section>
<div class="layout">
<section class="panel"><h3>01 · Analisis de una muestra</h3><p class="hint">Introduce valores manualmente o genera una lectura ficticia de sensores.</p><form id="form"><div class="fields"><div><label>HUMEDAD DEL SUELO (%)</label><input name="humedad" type="number" min="0" max="100" step=".1" value="48" required></div><div><label>TEMPERATURA (°C)</label><input name="temperatura" type="number" min="-20" max="80" step=".1" value="24" required></div><div><label>pH DEL SUELO</label><input name="ph" type="number" min="0" max="14" step=".01" value="6.6" required></div></div><button type="submit">Analizar con IA</button><button class="secondary" id="random" type="button">🎲 Generar datos ficticios</button></form><div id="result" class="result"><span class="hint">El resultado de la clasificacion aparecera aqui.</span></div></section>
<section class="panel"><h3>02 · Simulador automatico de sensores</h3><p class="hint">Crea lecturas inventadas como si existieran estaciones instaladas en el terreno.</p><div style="font-size:38px;margin:12px 0">🌱　🌿　🌳</div><p style="font-size:12px"><b>Motor IA:</b> algoritmo K vecinos mas cercanos (KNN).</p><p style="font-size:12px"><b>Fuente:</b> generador sintetico incorporado.</p><p style="font-size:12px"><b>Perfiles:</b> condicion humeda, intermedia y seca.</p><button id="batch">Simular 5 muestras</button><button class="dark" id="clear">Reiniciar demostracion</button><div class="demo-note">Los porcentajes muestran la votacion relativa del algoritmo entre perfiles ficticios, no una probabilidad cientifica de supervivencia vegetal.</div></section>
<section class="panel full"><h3>03 · Evolucion de las variables</h3><p class="hint">Graficos generados con las muestras ficticias analizadas durante esta sesion.</p><div class="chart-grid"><div><b style="font-size:11px">Humedad del suelo (%)</b><div class="chart-wrap"><canvas id="chartHum"></canvas></div></div><div><b style="font-size:11px">Temperatura del suelo (°C)</b><div class="chart-wrap"><canvas id="chartTemp"></canvas></div></div></div></section>
<section class="panel"><h3>04 · Distribucion de categorias</h3><p class="hint">Clasificaciones estimadas por la IA en esta sesion.</p><div class="chart-wrap" style="height:190px"><canvas id="chartCats"></canvas></div><div id="catLegend" class="chart-legend"></div></section>
<section class="panel"><h3>05 · Alertas inteligentes</h3><p class="hint">Avisos ilustrativos segun los umbrales de esta demostracion.</p><div id="alerts"><div class="empty">Todavia no se han generado alertas.</div></div></section>
<section class="panel full"><h3>06 · Historial y comparacion de muestras</h3><p class="hint">Registro de los ultimos analisis realizados.</p><div style="overflow-x:auto"><table><thead><tr><th>ID</th><th>Hora</th><th>Humedad</th><th>Temperatura</th><th>pH</th><th>Categoria estimada</th><th>Confianza KNN</th></tr></thead><tbody id="history"><tr><td colspan="7" class="empty">No hay muestras analizadas todavia.</td></tr></tbody></table></div></section>
<section class="panel full"><h3>07 · Estado del modelo</h3><div class="chart-legend"><span class="badge">ACTIVO</span><span class="badge">KNN · 5 vecinos</span><span class="badge">3 variables</span><span class="badge">Datos sinteticos</span></div><p class="hint" style="margin-top:10px">El prototipo demuestra un flujo de analisis y clasificacion. Para una investigacion cientifica real, el modelo debera entrenarse y validarse con mediciones comparables, categorias justificadas y muestras independientes.</p></section>
</div><footer>REFOREST-IA · Proyecto de feria de ciencias · Datos de demostracion completamente simulados</footer></main>
<script>
const $=id=>document.getElementById(id);let muestras=[];const colores=['#27865a','#d6a342','#5486b5'];
async function post(path,data={}){let r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});let d=await r.json();if(!d.ok)throw Error(d.error||'Error');return d}
function mostrarResultado(d){let bars=Object.entries(d.probabilidades).map(([c,p])=>`<div class="prob"><div class="prob-head"><b>${c}</b><b>${p}%</b></div><div class="bar"><div class="fill" style="width:${p}%"></div></div></div>`).join('');$('result').innerHTML=`<div class="result-title">CATEGORIA ESTIMADA</div><div class="big">${d.categoria}</div><div class="hint">Confianza relativa KNN: ${d.confianza}%</div><hr style="border:0;border-top:1px solid #e0eae1">${bars}`}
function add(d){muestras.unshift(d);if(muestras.length>40)muestras.pop();mostrarResultado(d);renderAll()}
function renderAll(){$('kTotal').textContent=muestras.length;if(muestras.length){let avg=k=>muestras.reduce((s,x)=>s+x.muestra[k],0)/muestras.length;$('kHum').textContent=avg('humedad').toFixed(1)+'%';$('kTemp').textContent=avg('temperatura').toFixed(1)+'°';$('kAlert').textContent=muestras.reduce((s,x)=>s+x.alertas.filter(a=>a.nivel==='Alerta').length,0)}else{$('kHum').textContent='—';$('kTemp').textContent='—';$('kAlert').textContent='0'}renderHistory();renderAlerts();drawLine('chartHum','humedad',0,100);drawLine('chartTemp','temperatura',10,40);drawCats()}
function renderHistory(){if(!muestras.length){$('history').innerHTML='<tr><td colspan="7" class="empty">No hay muestras analizadas todavia.</td></tr>';return}$('history').innerHTML=muestras.map(d=>`<tr><td>#${d.id}</td><td>${d.hora}</td><td>${d.muestra.humedad}%</td><td>${d.muestra.temperatura}°C</td><td>${d.muestra.ph}</td><td><span class="badge">${d.categoria}</span></td><td>${d.confianza}%</td></tr>`).join('')}
function renderAlerts(){let all=muestras.flatMap(d=>d.alertas.map(a=>({...a,id:d.id})));if(!all.length){$('alerts').innerHTML='<div class="empty">Todavia no se han generado alertas.</div>';return}$('alerts').innerHTML='<div class="alert-list">'+all.slice(0,8).map(a=>`<div class="alert ${a.nivel}"><b>${a.nivel} · Muestra #${a.id}</b><br>${a.mensaje}</div>`).join('')+'</div>'}
function setup(id){let c=$(id),rect=c.getBoundingClientRect(),dpr=window.devicePixelRatio||1;c.width=Math.max(280,rect.width)*dpr;c.height=200*dpr;let ctx=c.getContext('2d');ctx.scale(dpr,dpr);return {ctx,w:c.width/dpr,h:200}}
function drawLine(id,key,min,max){let {ctx,w,h}=setup(id),pad={l:34,r:12,t:12,b:25},cw=w-pad.l-pad.r,ch=h-pad.t-pad.b;ctx.clearRect(0,0,w,h);ctx.font='10px Segoe UI';ctx.strokeStyle='#e8eee9';ctx.fillStyle='#7b897f';for(let i=0;i<=4;i++){let y=pad.t+ch*i/4;ctx.beginPath();ctx.moveTo(pad.l,y);ctx.lineTo(w-pad.r,y);ctx.stroke();ctx.fillText((max-(max-min)*i/4).toFixed(0),2,y+3)}if(!muestras.length){ctx.fillText('Esperando muestras simuladas...',pad.l+12,h/2);return}let vals=muestras.slice().reverse().map(x=>x.muestra[key]),x=i=>pad.l+(vals.length===1?cw/2:i*cw/(vals.length-1)),y=v=>pad.t+(max-v)/(max-min)*ch;ctx.strokeStyle=key==='humedad'?'#27865a':'#d6a342';ctx.lineWidth=2.5;ctx.beginPath();vals.forEach((v,i)=>i?ctx.lineTo(x(i),y(v)):ctx.moveTo(x(i),y(v)));ctx.stroke();vals.forEach((v,i)=>{ctx.beginPath();ctx.arc(x(i),y(v),3,0,Math.PI*2);ctx.fillStyle=key==='humedad'?'#27865a':'#d6a342';ctx.fill()});ctx.fillStyle='#7b897f';ctx.fillText('Muestras recientes →',pad.l,h-5)}
function drawCats(){let {ctx,w,h}=setup('chartCats');ctx.clearRect(0,0,w,h);let counts={'Condicion humeda':0,'Condicion intermedia':0,'Condicion seca':0};muestras.forEach(x=>counts[x.categoria]=(counts[x.categoria]||0)+1);let vals=Object.values(counts),total=vals.reduce((a,b)=>a+b,0),cx=w/2,cy=92,r=65,inner=39;if(!total){ctx.fillStyle='#849087';ctx.font='12px Segoe UI';ctx.textAlign='center';ctx.fillText('Sin clasificaciones todavia',cx,cy);$('catLegend').innerHTML='';return}let start=-Math.PI/2;vals.forEach((v,i)=>{let end=start+v/total*Math.PI*2;ctx.beginPath();ctx.arc(cx,cy,r,start,end);ctx.arc(cx,cy,inner,end,start,true);ctx.closePath();ctx.fillStyle=colores[i];ctx.fill();start=end});ctx.textAlign='center';ctx.fillStyle='#20372a';ctx.font='bold 23px Segoe UI';ctx.fillText(total,cx,cy+4);ctx.font='10px Segoe UI';ctx.fillStyle='#718076';ctx.fillText('muestras',cx,cy+19);$('catLegend').innerHTML=Object.entries(counts).map(([k,v],i)=>`<span><i class="dot" style="background:${colores[i]}"></i>${k}: ${v}</span>`).join('')}
$('form').onsubmit=async e=>{e.preventDefault();try{add(await post('/analizar',Object.fromEntries(new FormData(e.target).entries())))}catch(x){alert(x.message)}};$('random').onclick=async()=>{try{add(await post('/aleatoria'))}catch(x){alert(x.message)}};$('batch').onclick=async()=>{try{let d=await post('/lote',{cantidad:5});d.resultados.forEach(add)}catch(x){alert(x.message)}};$('clear').onclick=async()=>{await post('/limpiar');muestras=[];$('result').innerHTML='<span class="hint">Los resultados apareceran aqui.</span>';renderAll()};window.addEventListener('resize',()=>{drawLine('chartHum','humedad',0,100);drawLine('chartTemp','temperatura',10,40);drawCats()});renderAll();
</script></body></html>'''

class Servidor(BaseHTTPRequestHandler):
    def responder(self, contenido, tipo='application/json; charset=utf-8', estado=200):
        if isinstance(contenido,str): contenido=contenido.encode('utf-8')
        self.send_response(estado);self.send_header('Content-Type',tipo);self.send_header('Content-Length',str(len(contenido)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(contenido)
    def json(self,obj,estado=200): self.responder(json.dumps(obj,ensure_ascii=False),estado=estado)
    def do_GET(self):
        if self.path=='/': self.responder(HTML,'text/html; charset=utf-8')
        else: self.responder('No encontrado','text/plain',404)
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length',0));raw=self.rfile.read(n);d=json.loads(raw.decode('utf-8')) if raw else {}
            if self.path=='/analizar': self.json({'ok':True,**analizar(validar(d),False)})
            elif self.path=='/aleatoria': self.json({'ok':True,**analizar(generar_muestra(),True)})
            elif self.path=='/lote':
                cantidad=max(1,min(10,int(d.get('cantidad',5))))
                self.json({'ok':True,'resultados':[analizar(generar_muestra(),True) for _ in range(cantidad)]})
            elif self.path=='/limpiar': HISTORIAL.clear();self.json({'ok':True})
            else: self.json({'ok':False,'error':'Ruta no encontrada'},404)
        except Exception as e: self.json({'ok':False,'error':str(e)},400)
    def log_message(self,fmt,*args): print('[REFOREST-IA]',fmt%args)

if __name__=='__main__':
    print(f'REFOREST-IA iniciado en el puerto {PORT}')
    print('Todos los datos son simulados. Detener con Ctrl + C.')
    HTTPServer((HOST,PORT),Servidor).serve_forever()
