from flask import Flask, render_template_string, request, jsonify, url_for
import json, os

app = Flask(__name__)

DATA_FILE = "votos.json"

def cargar_datos():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                if "votos" not in data:
                    data = {"votos": [0]*8}
        except json.JSONDecodeError:
            data = {"votos": [0]*8}
    else:
        data = {"votos": [0]*8}
    return data

def guardar_datos(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

html = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Encuesta Presidencial 2026 - CHILE</title>
  <style>
    body {
      margin: 0;
      font-family: 'Courier New', monospace;
      background: #000 url("{{ url_for('static', filename='logo-footer.png') }}") no-repeat center center fixed;
      background-size: 80%;
      background-repeat: no-repeat;
      background-position: center;
      color: #fff;
      overflow: hidden;
    }

    body::before {
      content: "";
      position: fixed;
      top: 0; left: 0;
      width: 100%; height: 100%;
      background: rgba(255,255,255,0.1);
      z-index: -2;
    }

    .titulo {
      margin: 70px auto 30px auto;
      font-size: 52px;
      font-weight: bold;
      color: #fff;
      display: flex;
      justify-content: center;
      flex-wrap: wrap;
      gap: 8px;
    }
    .titulo span {
      display: inline-block;
      animation: destello 2s infinite alternate;
      transition: transform 0.1s ease, text-shadow 0.1s ease;
    }

    @keyframes destello {
      from { opacity: 0.7; text-shadow: 0 0 8px cyan; }
      to   { opacity: 1; text-shadow: 0 0 25px white; }
    }

    @keyframes destelloSuper {
      from { opacity: 0.6; text-shadow: 0 0 20px #fff, 0 0 35px cyan, 0 0 55px #fff; }
      to   { opacity: 1; text-shadow: 0 0 30px #fff, 0 0 60px cyan, 0 0 90px #fff; }
    }

    @keyframes pulso {
      0%   { box-shadow: 0 0 10px cyan, 0 0 20px white; transform: scale(1); }
      50%  { box-shadow: 0 0 25px cyan, 0 0 50px white; transform: scale(1.08); }
      100% { box-shadow: 0 0 10px cyan, 0 0 20px white; transform: scale(1); }
    }

    .contenedor {
      backdrop-filter: blur(8px);
      background: rgba(0, 0, 0, 0.35);
      border-radius: 18px;
      padding: 30px;
      width: 85%;
      height: 80%;
      margin: 0 auto 50px auto;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      box-shadow: 0 12px 45px rgba(0,0,0,0.5);
      border: 1px solid rgba(0,255,255,0.25);
    }

    .ecualizador {
      display: flex;
      justify-content: space-around;
      align-items: flex-end;
      gap: 6px;
      height: 300px;
      overflow: hidden;
    }

    .columna {
      flex: 1;
      text-align: center;
      display: flex;
      flex-direction: column;
      justify-content: flex-end;
      align-items: center;
    }

    .barra {
      width: 36px;
      min-height: 40px;
      max-height: 320px;
      border-radius: 8px;
      background: currentColor;
      box-shadow: 0 0 6px currentColor, 0 0 14px currentColor;
      transition: height 0.1s linear;
    }

    .nombre {
      margin-top: 10px;
      margin-bottom: 6px;
      font-size: 24px;
      font-weight: bold;
      color: #fff;
      text-shadow: 0 0 8px currentColor, 0 0 15px currentColor;
      animation: destello 3s infinite alternate;
    }

    .porcentaje {
      font-size: 16px;
      margin-bottom: 6px;
      color: #eee;
      animation: destello 2s infinite alternate;
    }

    .boton-votar,
    .boton-musica {
      margin-top: 4px;
      background: transparent;
      color: #fff;
      border: 1px solid #fff;
      border-radius: 10px;
      cursor: pointer;
      font-weight: bold;
      animation: destelloSuper 1s infinite alternate;
    }

    .boton-votar:hover,
    .boton-musica:hover { background: rgba(255,255,255,0.1); }

    .boton-musica {
      font-size: 22px;
      padding: 12px 28px;
      animation: destelloSuper 1s infinite alternate, pulso 2s infinite;
    }

    .glitch { animation: glitch 0.3s linear; }

    @keyframes glitch {
      0% { transform: translate(0); text-shadow: 2px 0 red, -2px 0 cyan; }
      25% { transform: translate(-2px, 2px); text-shadow: -2px 0 lime, 2px 0 magenta; }
      50% { transform: translate(2px, -2px); text-shadow: 2px 0 yellow, -2px 0 blue; }
      75% { transform: translate(-1px, 1px); text-shadow: -2px 0 red, 2px 0 cyan; }
      100% { transform: translate(0); text-shadow: none; }
    }

    .mini-grafico {
      width: 60%;
      margin: 20px auto;
      min-height: 50px;
      background: rgba(255,255,255,0.04);
      border-radius: 8px;
      padding: 6px;
      display: flex;
      flex-direction: row;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }

    #mini {
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .barra-h {
      height: 8px;
      border-radius: 4px;
      background: currentColor;
      box-shadow: 0 0 8px currentColor;
      transition: width 0.3s ease;
    }

    .vinilo-ulala {
      display: flex;
      flex-direction: row;   /* vinilo y ulala lado a lado */
      align-items: center;
      gap: 20px;
    }

    #vinilo {
      width: 105px;
      height: 105px;
      border-radius: 50%;
      background: url("{{ url_for('static', filename='vinilo.png') }}") no-repeat center/cover;
      box-shadow: 0 0 15px cyan, 0 0 25px white, 0 0 45px cyan;
      animation: girar 3s linear infinite, destelloVinilo 1.5s infinite alternate;
    }

    .ulala {
      max-width: 85px;   /* más pequeña que el vinilo */
      height: auto;
      animation: bailar 1s infinite alternate;
      filter: drop-shadow(0 0 12px cyan);
    }

    @keyframes girar {
      from { transform: rotate(0deg); }
      to   { transform: rotate(360deg); }
    }

    @keyframes destelloVinilo {
      from { filter: brightness(1); box-shadow: 0 0 15px cyan, 0 0 25px white; }
      to   { filter: brightness(1.3); box-shadow: 0 0 25px cyan, 0 0 45px white; }
    }

    @keyframes bailar {
      0%   { transform: translateY(0) rotate(-2deg) scale(1); }
      50%  { transform: translateY(-12px) rotate(2deg) scale(1.05); }
      100% { transform: translateY(0) rotate(-2deg) scale(1); }
    }

    .volumen {
      text-align:center;
      margin:12px 0;
      color:#00fff2;
      animation: destello 2s infinite alternate;
    }

    .pie {
      text-align:center;
      font-size:20px;
      font-weight:bold;
      color:#fff;
      margin-top: 20px;
      animation: destello 2s infinite alternate;
    }
  </style>
</head>
<body>
  <div class="titulo">
    <span>E</span><span>N</span><span>C</span><span>U</span><span>E</span><span>S</span><span>T</span><span>A</span>
    <span>&nbsp;</span>
    <span>P</span><span>R</span><span>E</span><span>S</span><span>I</span><span>D</span><span>E</span><span>N</span><span>C</span><span>I</span><span>A</span><span>L</span>
    <span>&nbsp;</span>
    <span>2</span><span>0</span><span>2</span><span>6</span>
    <span>&nbsp;</span>
    <span>-</span>
    <span>&nbsp;</span>
    <span>C</span><span>H</span><span>I</span><span>L</span><span>E</span>
  </div>

  <div class="contenedor">
    <div class="ecualizador" id="candidatos"></div>

    <div class="mini-grafico">
      <div id="mini"></div>
      <div class="vinilo-ulala">
        <div id="vinilo"></div>
        <img src="{{ url_for('static', filename='ulala.png') }}" alt="Ulala" class="ulala">
      </div>
    </div>

    <div class="volumen">
      <button class="boton-musica" id="playPause">Go Go Kaiser</button>
    </div>

    <div class="pie">
      Visitas: <span id="visitas">0</span> — Creado con IA por Gotohatji 2025 - CHILE
    </div>
  </div>

  <audio id="musica" autoplay></audio>

  <script>
    const musica = document.getElementById("musica");
    const btn = document.getElementById("playPause");

    const playlist = [
      "{{ url_for('static', filename='musica1.mp3') }}",
      "{{ url_for('static', filename='musica2.mp3') }}",
      "{{ url_for('static', filename='musica3.mp3') }}"
    ];
    let currentSong = 0;
    musica.src = playlist[currentSong];
    musica.volume = 0.4; // volumen fijo al 40%

    musica.addEventListener("ended", () => {
      currentSong = (currentSong + 1) % playlist.length;
      musica.src = playlist[currentSong];
      musica.play();
    });

    btn.addEventListener("click", () => {
      if (musica.paused) {
        musica.muted = false;
        musica.play().then(() => {
          audioCtx.resume().then(() => animar());
        });
        btn.textContent = "⏸ Pausar";
      } else {
        musica.pause();
        btn.textContent = "Go Go Kaiser";
      }
    });

    const candidatos = [
      "Johannes Kaiser","José Antonio Kast","Evelyn Matthei","Franco Parisi",
      "Harold Mayne-Nicholls","Marco Enríquez-Ominami","Eduardo Artés","Jeannette Jara"
    ];
    const colores = {
      "Johannes Kaiser": "#2979ff","José Antonio Kast": "#00e5ff",
      "Evelyn Matthei": "#ffea00","Franco Parisi": "#76ff03",
      "Harold Mayne-Nicholls": "#ff9100","Marco Enríquez-Ominami": "#d500f9",
      "Eduardo Artés": "#00ff95","Jeannette Jara": "#ff1744"
    };

    let votos = {{ votos|tojson }};
    document.getElementById("visitas").textContent = {{ visitas }};

    function render() {
      const div = document.getElementById('candidatos');
      const mini = document.getElementById('mini');
      div.innerHTML = ''; mini.innerHTML = '';

      const total = votos.reduce((a,b)=>a+b,0);

      candidatos.forEach((nombre,i)=>{
        const col = document.createElement('div'); col.className='columna';

        const pct = document.createElement('div'); pct.className='porcentaje';
        pct.id = 'pct-' + i;
        pct.textContent = total>0 ? ((votos[i]/total*100).toFixed(1))+"%" : "0.0%";

        const barra = document.createElement('div'); barra.className='barra';
        barra.id = 'barra-' + i;
        barra.style.color = colores[nombre] || '#999';

        const nom = document.createElement('div'); nom.className='nombre'; nom.textContent=nombre;

        const boton = document.createElement('button'); boton.className='boton-votar';
        boton.textContent='Votar'; boton.onclick = ()=>{ votar(i, boton); };

        col.appendChild(pct); col.appendChild(barra); col.appendChild(nom); col.appendChild(boton);
        div.appendChild(col);

        const barH = document.createElement('div');
        barH.className='barra-h'; barH.id = 'barra-h-' + i;
        barH.style.color = colores[nombre] || '#999';
        mini.appendChild(barH);
      });
    }

    function votar(i, boton){
      votos[i]++;
      fetch("/votar", {
        method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify({index:i})
      }).then(r=>r.json()).then(data=>{
        votos=data.votos; render();
      });
      boton.classList.add('glitch');
      setTimeout(()=> boton.classList.remove('glitch'), 300);
    }

    const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    const source = audioCtx.createMediaElementSource(musica);
    const analyser = audioCtx.createAnalyser();
    source.connect(analyser);
    analyser.connect(audioCtx.destination);
    analyser.fftSize = 256;

    const bufferLength = analyser.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);

    function animar() {
      analyser.getByteFrequencyData(dataArray);
      const total = votos.reduce((a,b)=>a+b,0);

      candidatos.forEach((_, i) => {
        const barra = document.getElementById('barra-' + i);
        const pct = document.getElementById('pct-' + i);
        const barraH = document.getElementById('barra-h-' + i);

        if (barra && pct && barraH) {
          let base = votos[i] * 5;
          let nivel = dataArray[i*2 % bufferLength] / 2;
          let nuevaAltura = 40 + base + nivel;
          if (nuevaAltura > 320) nuevaAltura = 320;
          barra.style.height = nuevaAltura + "px";
          pct.textContent = total>0 ? (votos[i]/total*100).toFixed(1)+"%" : "0.0%";
          barraH.style.width = (total>0 ? (votos[i]/total*100) : 2) + nivel/3 + "%";
        }
      });

      const letras = document.querySelectorAll(".titulo span");
      letras.forEach((letra, idx) => {
        let nivel = dataArray[(idx * 3) % bufferLength] / 255;
        let escala = 1 + nivel * 0.6;
        letra.style.transform = `scale(${escala})`;
      });

      requestAnimationFrame(animar);
    }

    render();

    musica.play().then(() => {
      audioCtx.resume().then(() => animar());
    }).catch(() => {
      document.body.addEventListener("click", () => {
        musica.play().then(() => {
          audioCtx.resume().then(() => animar());
        });
      }, { once: true });
    });
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    visitas = cargar_datos()
    return render_template_string(html, votos=visitas["votos"], visitas=1)

@app.route("/votar", methods=["POST"])
def votar():
    data = cargar_datos()
    votos = data["votos"]
    idx = request.json["index"]
    if 0 <= idx < len(votos):
        votos[idx] += 1
    data["votos"] = votos
    guardar_datos(data)
    return jsonify({"votos": votos})

if __name__ == "__main__":
    print("✅ Servidor corriendo en http://127.0.0.1:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
