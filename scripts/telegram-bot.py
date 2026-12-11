#!/usr/bin/env python3
"""9RouterX Telegram manager + setup page. Stdlib only."""
import json, time, os, re, threading, time, urllib.request, urllib.error, http.cookiejar
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

BASE = os.path.dirname(os.path.abspath(__file__))
CONF = os.path.join(BASE, "config.json")
ROUTER = "http://127.0.0.1:20128"
state = {}  # chat_id -> flow dict

def load_conf():
    try:
        with open(CONF) as f: return json.load(f)
    except Exception:
        return {}

def save_conf(c):
    with open(CONF, "w") as f: json.dump(c, f)
    os.chmod(CONF, 0o600)

# ---------------- 9RouterX API ----------------
class Router:
    def __init__(self, password):
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))
        self.password = password
        self.login()
    def login(self):
        self.call("POST", "/api/auth/login", {"password": self.password})
    def call(self, m, p, b=None):
        r = urllib.request.Request(ROUTER + p, method=m,
            data=json.dumps(b).encode() if b is not None else None,
            headers={"Content-Type": "application/json"})
        try:
            with self.op.open(r, timeout=60) as x:
                return x.status, json.loads(x.read() or b"{}")
        except urllib.error.HTTPError as e:
            try: return e.code, json.loads(e.read() or b"{}")
            except Exception: return e.code, {}
    def nodes(self):
        c, d = self.call("GET", "/api/provider-nodes")
        return d.get("nodes", []) if c == 200 else []
    def models(self):
        c, d = self.call("GET", "/api/models/custom")
        return d.get("models", []) if c == 200 else []
    def add_provider(self, name, base, keys, models):
        prefix = re.sub(r"[^a-z0-9-]", "-", name.lower()).strip("-")[:24] or "provider"
        c, d = self.call("POST", "/api/provider-nodes",
            {"name": name, "prefix": prefix, "apiType": "chat", "baseUrl": base,
             "type": "openai-compatible", "urlSuffix": prefix})
        if c not in (200, 201):
            return False, f"Gagal bikin node ({c}): {str(d)[:200]}"
        pid = f"openai-compatible-chat-{prefix}"
        ok_keys = 0
        for i, k in enumerate(keys):
            c, d = self.call("POST", "/api/connections",
                {"provider": pid, "authType": "compatible", "apiKey": k,
                 "name": f"{name} Key {i+1}", "defaultModel": models[0] if models else ""})
            if c in (200, 201): ok_keys += 1
        ok_models = 0
        for m in models:
            c, d = self.call("POST", "/api/models/custom",
                {"providerAlias": prefix, "id": m, "type": "llm", "name": m})
            if c in (200, 201): ok_models += 1
        return True, (f"Provider <b>{name}</b> terpasang.\n"
                      f"• Prefix: <code>{prefix}</code>\n• API key: {ok_keys}/{len(keys)}\n"
                      f"• Model: {ok_models}/{len(models)}\n"
                      f"Pakai model: <code>{prefix}/&lt;model-id&gt;</code>")

    def generic(self, m, p, b=None):
        return self.call(m, p, b)

def router():
    return Router(load_conf().get("dashboard_password", "123456"))

# ---------------- Telegram ----------------
def tg(method, payload):
    token = load_conf().get("bot_token", "")
    if not token: return {}
    r = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}",
        data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=70) as x:
            return json.loads(x.read() or b"{}")
    except Exception:
        return {}

MENU = {"inline_keyboard": [
    [{"text": "📊 Status", "callback_data": "status"}, {"text": "🧩 Provider", "callback_data": "providers"}],
    [{"text": "➕ Tambah Provider", "callback_data": "add"}, {"text": "🤖 Model", "callback_data": "models"}],
    [{"text": "🌐 Proxy Pool", "callback_data": "proxy"}, {"text": "🔑 API Key Router", "callback_data": "keys"}],
    [{"text": "🧬 Combo", "callback_data": "combos"}, {"text": "🗑 Hapus Provider", "callback_data": "del_provider"}],
    [{"text": "🧪 Test Model", "callback_data": "test"}, {"text": "📈 Statistik", "callback_data": "stats"}],
    [{"text": "💾 Backup ZIP", "callback_data": "backup"}, {"text": "🔐 Ganti Password", "callback_data": "chpw"}],
    [{"text": "❓ Bantuan", "callback_data": "help"}],
]}

def delete_msg(chat, mid):
    if mid:
        tg("deleteMessage", {"chat_id": chat, "message_id": mid})

def send(chat, text, kb=MENU):
    payload={"chat_id": chat, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}
    if kb: payload["reply_markup"]=kb
    tg("sendMessage", payload)

def allowed(uid):
    ids = load_conf().get("allowed_ids", [])
    return not ids or uid in ids

def home_text():
    r=router(); nodes=r.nodes(); models=r.models()
    _c,_conns=r.generic("GET","/api/connections"); _conns=_conns if isinstance(_conns,list) else []
    _aktif=sum(1 for x in _conns if x.get("isActive")); _non=len(_conns)-_aktif
    c,st=r.generic("GET","/api/usage/stats")
    st=st if isinstance(st,dict) else {}
    return ("🚀 <b>Nexora 9RouterX</b>\n"
    "<blockquote><b>Provider :</b> <code>"+f"{_aktif} aktif" + (f", {_non} nonaktif" if _non else "") + "</code>\n"
    f"<b>Model    :</b> <code>{len(models)} model terdaftar</code>\n"
    "<b>Base URL :</b> <code>https://xrouter.zelixofficial.eu.cc/v1</code>\n"
    "<b>Status   :</b> <code>online</code>\n"
    f"<b>Request  :</b> <code>{st.get('totalRequests',0)} total, {st.get('totalErrors',0)} error, sukses {st.get('successRate',0)}%</code>\n"
    f"<b>Token    :</b> <code>prompt {st.get('totalPromptTokens',0)}, completion {st.get('totalCompletionTokens',0)}, cached {st.get('totalCachedTokens',0)}</code>\n"
    f"<b>Biaya    :</b> <code>{st.get('totalCost',0)}</code></blockquote>\n"
    "<b>Klik menu di bawah 👇</b>")

def send_photo(chat, path, caption):
    import uuid
    cfg=load_conf(); token=cfg.get("bot_token","")
    boundary=uuid.uuid4().hex
    data=open(path,"rb").read()
    body=b""
    for name,val in [("chat_id",str(chat)),("caption",caption),("parse_mode","HTML"),("reply_markup",json.dumps(MENU))]:
        body+=f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{val}\r\n".encode()
    body+=f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"banner.webp\"\r\nContent-Type: image/webp\r\n\r\n".encode()+data+f"\r\n--{boundary}--\r\n".encode()
    req=urllib.request.Request(f"https://api.telegram.org/bot{token}/sendPhoto",data=body,headers={"Content-Type":f"multipart/form-data; boundary={boundary}"})
    try: urllib.request.urlopen(req,timeout=60).read()
    except Exception as e: print("photo err",e)

def handle_text(chat, uid, text):
    if not allowed(uid):
        send(chat, "⛔ Akun ini belum diizinkan mengelola 9RouterX.", None); return
    flow = state.get(chat)
    if text.startswith("/start") or text.startswith("/menu"):
        state.pop(chat, None)
        send_photo(chat, os.path.join(BASE,"banner.webp"), home_text())
        return
    if text.startswith("/batal"):
        state.pop(chat, None); send(chat, "Dibatalkan. Kembali ke menu 👇"); return
    if not flow:
        send(chat, "Pilih menu di bawah 👇"); return
    step = flow["step"]
    if step == "proxy_add":
        lines=[x.strip() for x in text.splitlines() if x.strip()]
        name=lines[0] if lines else "proxy"
        url=lines[1] if len(lines)>1 else ""
        state.pop(chat,None)
        c,d=router().generic("POST","/api/proxy-pools",{"name":name,"url":url,"proxyUrl":url,"type":"http"})
        send(chat, f"{'✅' if c in (200,201) else '⚠️'} Proxy pool <b>{name}</b>: {c} {str(d)[:180]}")
        return
    if step == "chpw_current":
        cur=text.strip(); r=Router(cur); c,d=r.generic("GET","/api/provider-nodes")
        if c!=200: state.pop(chat,None); send(chat,"⚠️ Password sekarang salah, bot belum tersambung. Ulangi dari menu."); return
        cfg=load_conf(); cfg["dashboard_password"]=cur; save_conf(cfg)
        state[chat]={"step":"chpw_new","current":cur}
        send(chat,"✅ Bot tersambung lagi. Sekarang kirim <b>password baru</b> (minimal 8 karakter), atau kirim /skip kalau nggak jadi ganti.",None); return
    if step == "chpw_new":
        flow=state.pop(chat,None); new=text.strip()
        if new=="/skip": send(chat,"Oke, password tetap. Bot sudah tersambung."); return
        if len(new)<8: send(chat,"⚠️ Password minimal 8 karakter. Ulangi dari menu."); return
        r=Router(flow["current"])
        c,d=r.generic("PUT","/api/settings",{"currentPassword":flow["current"],"newPassword":new})
        if c in (200,204):
            cfg=load_conf(); cfg["dashboard_password"]=new; save_conf(cfg)
            send(chat,"✅ Password dashboard berhasil diganti. Hapus pesan password tadi dari chat ya.")
        else: send(chat,f"⚠️ Gagal ganti password ({c}): {str(d)[:180]}")
        return
    if step == "combo_add":
        lines=[x.strip() for x in text.splitlines() if x.strip()]
        name=lines[0] if lines else "combo"; models=lines[1:]
        state.pop(chat,None)
        c,d=router().generic("POST","/api/combos",{"name":name,"models":models})
        send(chat,f"{'✅' if c in (200,201) else '⚠️'} Combo <b>{name}</b> ({len(models)} model): {c} {str(d)[:160]}")
        return
    if step == "key_add":
        state.pop(chat,None)
        c,d=router().generic("POST","/api/keys",{"name":text.strip()})
        key=d.get("key","") if isinstance(d,dict) else ""
        send(chat, f"🔑 API key <b>{text.strip()}</b> dibuat:\n<code>{key}</code>\nSimpan, jangan sebar." if key else f"⚠️ Gagal: {c} {str(d)[:180]}")
        return
    if step == "name":
        flow["name"] = text.strip(); flow["step"] = "base"
        send(chat, f"Nama: <b>{flow['name']}</b>\n\n2️⃣ Kirim <b>Base URL</b> provider\nContoh: <code>https://api.contoh.com/v1</code>", None)
    elif step == "base":
        if not text.strip().startswith("http"):
            send(chat, "Base URL harus diawali http/https. Coba lagi:", None); return
        flow["base"] = text.strip().rstrip("/"); flow["step"] = "keys"
        send(chat, "3️⃣ Kirim <b>API key</b>.\nBoleh bulk: satu key per baris.", None)
    elif step == "keys":
        keys = [k.strip() for k in re.split(r"[\n,]+", text) if k.strip()]
        if not keys:
            send(chat, "API key kosong. Kirim lagi:", None); return
        flow["keys"] = keys; flow["step"] = "models"
        send(chat, f"✅ {len(keys)} API key diterima.\n\n4️⃣ Kirim <b>ID model</b> (boleh bulk, satu per baris).\nOpsional — kirim /skip kalau mau lewati.", None)
    elif step == "models":
        flow["models"] = [] if text.strip() == "/skip" else [m.strip() for m in re.split(r"[\n,]+", text) if m.strip()]
        flow["step"] = "confirm"
        kb = {"inline_keyboard": [[{"text": "✅ Pasang sekarang", "callback_data": "confirm_add"},
                                   {"text": "✖️ Batal", "callback_data": "cancel_add"}]]}
        send(chat, "🧾 <b>Konfirmasi provider</b>\n"
                   f"• Nama: <b>{flow['name']}</b>\n• Base URL: <code>{flow['base']}</code>\n"
                   f"• API key: {len(flow['keys'])} (disembunyikan)\n"
                   f"• Model: {len(flow['models'])}\n" +
                   ("\n".join(f"  – <code>{m}</code>" for m in flow["models"][:15])), kb)

def handle_cb(chat, uid, data, cb_id, mid=None):
    delete_msg(chat, mid)
    tg("answerCallbackQuery", {"callback_query_id": cb_id})
    if not allowed(uid):
        send(chat, "⛔ Akun ini belum diizinkan.", None); return
    if data == "status":
        try:
            r = router(); nodes = r.nodes(); models = r.models()
            send(chat, f"📊 <b>Status 9RouterX</b>\n• Dashboard: online\n• Provider custom: {len(nodes)}\n• Model custom: {len(models)}\n• API: <code>https://xrouter.zelixofficial.eu.cc/v1</code>")
        except Exception as e:
            send(chat, f"⚠️ Router tidak merespons: {e}")
    elif data == "providers":
        r=router(); nodes=r.nodes()
        c,conns=r.generic("GET","/api/connections")
        conns=conns if isinstance(conns,list) else []
        lines="\n".join(f"{'🟢' if x.get('isActive') else '🔴'} <b>{x.get('name')}</b> <code>{x.get('provider')}</code>" for x in conns) or "Belum ada provider."
        kb={"inline_keyboard":[[{"text":f"{'⏸ Nonaktifkan' if x.get('isActive') else '▶️ Aktifkan'} {x.get('name')}","callback_data":f"toggle:{x.get('id')}:{0 if x.get('isActive') else 1}"}] for x in conns]+[[{"text":"⬅️ Menu","callback_data":"menu"}]]}
        send(chat,f"🧩 <b>Provider ({len(conns)})</b>\n<blockquote>{lines}</blockquote>\nKlik tombol buat aktif/nonaktif:",kb)
    elif data.startswith("toggle:"):
        _,cid,val=data.split(":")
        c,d=router().generic("PATCH",f"/api/connections/{cid}",{"isActive":bool(int(val))})
        send(chat,f"{'✅ Provider diaktifkan.' if val=='1' else '⏸ Provider dinonaktifkan.'}" if c in (200,204) else f"⚠️ Gagal ({c}): {str(d)[:180]}")
    elif data == "models":
        models = router().models()
        if not models: send(chat, "Belum ada model custom.")
        else:
            lines = "\n".join(f"• <code>{m.get('providerAlias')}/{m.get('id')}</code>" for m in models[:40])
            kb={"inline_keyboard":[[{"text":f"🗑 {m.get('providerAlias')}/{m.get('id')}","callback_data":f"delm:{i}"}] for i,m in enumerate(models[:40])]+[[{"text":"⬅️ Menu","callback_data":"menu"}]]}
            send(chat, f"🤖 <b>Model custom ({len(models)})</b>\n<blockquote>{lines}</blockquote>\nKlik tombol buat hapus model per provider:",kb)
    elif data.startswith("delm:"):
        idx=int(data[5:]); models=router().models()
        if idx>=len(models): send(chat,"Model sudah tidak ada."); return
        m=models[idx]
        c,d=router().generic("DELETE","/api/models/custom",{"providerAlias":m.get("providerAlias"),"id":m.get("id")})
        if c not in (200,204):
            c,d=router().generic("DELETE",f"/api/models/custom?providerAlias={m.get('providerAlias')}&id={m.get('id')}")
        send(chat,f"✅ Model <code>{m.get('providerAlias')}/{m.get('id')}</code> dihapus." if c in (200,204) else f"⚠️ Gagal hapus model ({c}): {str(d)[:180]}")
    elif data == "add":
        state[chat] = {"step": "name"}
        send(chat, "➕ <b>Tambah Provider</b>\n\n1️⃣ Kirim <b>nama provider</b>\nContoh: <code>MasB Bansos</code>\n\nKirim /batal untuk berhenti.", None)
    elif data == "confirm_add":
        flow = state.pop(chat, None)
        if not flow: send(chat, "Sesi habis, mulai lagi dari menu."); return
        send(chat, "⏳ Memasang provider…", None)
        ok, msg = router().add_provider(flow["name"], flow["base"], flow["keys"], flow["models"])
        send(chat, ("✅ " if ok else "⚠️ ") + msg)
    elif data == "cancel_add":
        state.pop(chat, None); send(chat, "Dibatalkan. Kembali ke menu 👇")
    elif data == "proxy":
        c,d=router().generic("GET","/api/proxy-pools")
        pools=d.get("proxyPools",[]) if isinstance(d,dict) else []
        kb={"inline_keyboard":[[{"text":"➕ Tambah Proxy","callback_data":"proxy_add"}]]+[[{"text":f"🗑 {p.get('name')}","callback_data":f"delproxy:{p.get('id')}"}] for p in pools]+[[{"text":"⬅️ Menu","callback_data":"menu"}]]}
        lines="\n".join(f"• <b>{p.get('name')}</b> <code>{p.get('url') or p.get('proxyUrl') or ''}</code>" for p in pools) or "Belum ada proxy pool."
        send(chat,f"🌐 <b>Proxy Pool ({len(pools)})</b>\n{lines}",kb)
    elif data == "proxy_add":
        state[chat]={"step":"proxy_add"}
        send(chat,"🌐 <b>Tambah Proxy Pool</b>\nKirim 2 baris:\n<code>nama-proxy\nhttp://user:pass@host:port</code>",None)
    elif data == "keys":
        c,d=router().generic("GET","/api/keys")
        keys=d if isinstance(d,list) else []
        kb={"inline_keyboard":[[{"text":"➕ Buat API Key","callback_data":"key_add"}]]+[[{"text":f"🗑 {k.get('name') or k.get('id')}","callback_data":f"delk:{k.get('id')}"}] for k in keys]+[[{"text":"⬅️ Menu","callback_data":"menu"}]]}
        lines="\n".join(f"• <b>{k.get('name') or k.get('id')}</b>" for k in keys) or "Belum ada API key."
        send(chat,f"🔑 <b>API Key Router ({len(keys)})</b>\n<blockquote>{lines}</blockquote>",kb)
    elif data == "key_add":
        import time
        name=f"key-{int(time.time())}"
        c,d=router().generic("POST","/api/keys",{"name":name})
        key=d.get("key","") if isinstance(d,dict) else ""
        send(chat, f"🔑 <b>API key baru</b>\n<blockquote><b>Nama :</b> <code>{name}</code>\n<b>Key  :</b> <code>{key}</code></blockquote>\nSimpan baik-baik, jangan sebar." if key else f"⚠️ Gagal buat key: {c} {str(d)[:180]}")
    elif data == "combos":
        c,d=router().generic("GET","/api/combos")
        combos=d if isinstance(d,list) else d.get("combos",[])
        lines="\n".join(f"• <b>{x.get('name')}</b>: {', '.join(x.get('models',[]))}" for x in combos) or "Belum ada combo. Bikin combo dari dashboard dulu."
        kb={"inline_keyboard":[[{"text":"➕ Buat Combo","callback_data":"combo_add"}],[{"text":"⬅️ Menu","callback_data":"menu"}]]}
        send(chat,f"🧬 <b>Combo ({len(combos)})</b>\n<blockquote>{lines}</blockquote>",kb)
    elif data == "del_provider":
        nodes=router().nodes()
        if not nodes: send(chat,"Tidak ada provider custom.")
        else:
            kb={"inline_keyboard":[[{"text":f"🗑 {n.get('name')}","callback_data":f"delp:{n.get('id')}"}] for n in nodes]+[[{"text":"⬅️ Menu","callback_data":"menu"}]]}
            send(chat,"🗑 <b>Hapus provider</b>\nPilih yang mau dihapus:",kb)
    elif data.startswith("delp:"):
        nid=data[5:]
        c,d=router().generic("DELETE",f"/api/provider-nodes/{nid}")
        send(chat,f"{'✅ Provider dihapus.' if c in (200,204) else f'⚠️ Gagal hapus ({c}): {str(d)[:180]}'}")
    elif data == "menu":
        send(chat, home_text())
    elif data == "test":
        models=router().models()
        kb={"inline_keyboard":[[{"text":f"🧪 {m.get('providerAlias')}/{m.get('id')}","callback_data":f"testm:{i}"}] for i,m in enumerate(models[:20])]+[[{"text":"⬅️ Menu","callback_data":"menu"}]]}
        send(chat,"🧪 <b>Test Model</b>\nPilih model, bot kirim prompt kecil:",kb)
    elif data.startswith("testm:"):
        idx=int(data[6:]); models=router().models(); m=models[idx]
        send(chat,f"⏳ Ngetes <code>{m.get('providerAlias')}/{m.get('id')}</code>…",None)
        import time; t0=time.time()
        key=open("/opt/9routerx/hermes-key.txt").read().strip() if os.path.exists("/opt/9routerx/hermes-key.txt") else ""
        req=urllib.request.Request("http://127.0.0.1:20128/v1/chat/completions",method="POST",data=json.dumps({"model":f"{m.get('providerAlias')}/{m.get('id')}","messages":[{"role":"user","content":"Balas: ok"}],"max_tokens":20}).encode(),headers={"Content-Type":"application/json","Authorization":f"Bearer {key}"})
        try:
            with urllib.request.urlopen(req,timeout=60) as x:
                d=json.loads(x.read()); txt=d["choices"][0]["message"]["content"][:200]
            send(chat,f"✅ <b>{m.get('providerAlias')}/{m.get('id')}</b> jawab dalam {time.time()-t0:.1f}s:\n<blockquote>{txt}</blockquote>")
        except Exception as e:
            send(chat,f"⚠️ <b>{m.get('providerAlias')}/{m.get('id')}</b> gagal ({time.time()-t0:.1f}s): {str(e)[:200]}")
    elif data == "stats":
        c,st=router().generic("GET","/api/usage/stats"); st=st if isinstance(st,dict) else {}
        send(chat,f"📈 <b>Statistik Router</b>\n<blockquote><b>Request :</b> <code>{st.get('totalRequests',0)} total, {st.get('totalErrors',0)} error, sukses {st.get('successRate',0)}%</code>\n<b>Token   :</b> <code>prompt {st.get('totalPromptTokens',0)}, completion {st.get('totalCompletionTokens',0)}, cached {st.get('totalCachedTokens',0)}</code>\n<b>Biaya   :</b> <code>{st.get('totalCost',0)}</code></blockquote>")
    elif data.startswith("delk:"):
        c,d=router().generic("DELETE",f"/api/keys/{data[5:]}")
        send(chat,"✅ API key dihapus." if c in (200,204) else f"⚠️ Gagal ({c}): {str(d)[:160]}")
    elif data.startswith("delproxy:"):
        c,d=router().generic("DELETE",f"/api/proxy-pools/{data[9:]}")
        send(chat,"✅ Proxy dihapus." if c in (200,204) else f"⚠️ Gagal ({c}): {str(d)[:160]}")
    elif data == "combo_add":
        state[chat]={"step":"combo_add"}
        send(chat,"🧬 <b>Buat Combo</b>\nBaris 1 nama combo, baris berikutnya model satu per baris:\n<code>combo-utama\nmasb/glm-5.3-flash\nstd/st/deepseek-v4.1-flash-free</code>",None)
    elif data == "backup":
        import zipfile,io
        send(chat,"⏳ Menyiapkan backup ZIP lengkap…",None)
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
            r=router()
            for name,path in [("provider-nodes.json","/api/provider-nodes"),("connections.json","/api/connections"),("models.json","/api/models/custom"),("keys.json","/api/keys"),("proxy-pools.json","/api/proxy-pools"),("combos.json","/api/combos"),("settings.json","/api/settings"),("usage.json","/api/usage/stats")]:
                c,d=r.generic("GET",path); z.writestr(name,json.dumps(d,indent=2,ensure_ascii=False))
            if os.path.exists("/opt/9routerx/data/data.sqlite"): z.write("/opt/9routerx/data/data.sqlite","data.sqlite")
        cfg=load_conf(); token=cfg.get("bot_token","")
        import uuid; boundary=uuid.uuid4().hex; body=b""
        for name,val in [("chat_id",str(chat)),("caption","💾 Backup lengkap Nexora 9RouterX")]:
            body+=f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{val}\r\n".encode()
        body+=f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"nexora-9routerx-backup.zip\"\r\nContent-Type: application/zip\r\n\r\n".encode()+buf.getvalue()+f"\r\n--{boundary}--\r\n".encode()
        req=urllib.request.Request(f"https://api.telegram.org/bot{token}/sendDocument",data=body,headers={"Content-Type":f"multipart/form-data; boundary={boundary}"})
        try: urllib.request.urlopen(req,timeout=120).read(); send(chat,"✅ Backup terkirim. Simpan di tempat aman, isinya sensitif.")
        except Exception as e: send(chat,f"⚠️ Gagal kirim backup: {e}")
    elif data == "chpw":
        state[chat]={"step":"chpw_current"}
        send(chat,"🔐 Kirim <b>password dashboard lo yang sekarang</b> dulu buat nyambungin bot. Setelah berhasil, hapus pesan itu.",None)
    elif data == "help":
        send(chat, "❓ <b>Bantuan</b>\n• /menu — menu utama\n• /batal — batalkan proses tambah provider\n• Tambah Provider: nama → base URL → API key (bulk) → model (bulk/opsional)")

def poll():
    offset = 0
    while True:
        if not load_conf().get("bot_token"):
            time.sleep(5); continue
        res = tg("getUpdates", {"offset": offset, "timeout": 50})
        for u in res.get("result", []):
            offset = u["update_id"] + 1
            try:
                if "message" in u:
                    m = u["message"]
                    handle_text(m["chat"]["id"], m["from"]["id"], m.get("text", ""))
                elif "callback_query" in u:
                    q = u["callback_query"]
                    handle_cb(q["message"]["chat"]["id"], q["from"]["id"], q.get("data", ""), q["id"], q["message"]["message_id"])
            except Exception as e:
                print("handler error", e, flush=True)

# ---------------- Setup page (Advanced → Telegram Connect) ----------------
PAGE = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>9RouterX — Telegram Connect</title>
<style>body{font-family:system-ui;background:#111;color:#f5f0e6;margin:0;padding:24px}
.card{max-width:520px;margin:auto;background:#1b1a16;border:2px solid #f5f0e6;border-radius:14px;padding:22px}
label{display:block;font-size:12px;letter-spacing:.1em;text-transform:uppercase;margin:14px 0 5px;color:#c9c2ab}
input{width:100%;box-sizing:border-box;padding:11px;border-radius:8px;border:2px solid #454136;background:#0d0c09;color:#fff}
button{margin-top:18px;width:100%;padding:12px;border:0;border-radius:8px;background:#ff4d22;color:#fff;font-weight:800;cursor:pointer}
small{color:#a9a496}</style></head><body><div class="card">
<h2>Telegram Connect</h2><small>Sambungkan bot Telegram untuk mengelola 9RouterX: status, provider, model, tambah provider bulk.</small>
<form method="post">
<label>Password dashboard 9RouterX</label><input name="dashboard_password" type="password" required>
<label>Bot token (dari BotFather)</label><input name="bot_token" required placeholder="123456:ABC...">
<label>ID Telegram kamu (boleh lebih dari satu, pisah koma)</label><input name="allowed_ids" required placeholder="8543705474">
<button>Simpan &amp; Aktifkan Bot</button></form>
<p><small>Token disimpan di server (chmod 600), tidak ditampilkan lagi. Setelah simpan, buka bot kamu dan kirim /start.</small></p>
</div></body></html>"""


# --- Sidebar clone: upstream Sidebar.svelte/nav.ts structure & sizes ---
_ICONS = {
 "api": "<circle cx='12' cy='12' r='2.2'/><path d='M12 9.8V5M12 19v-4.8M9.8 12H5M19 12h-4.8'/><rect x='9.5' y='2.5' width='5' height='5' rx='1' transform='rotate(45 12 5)'/><rect x='9.5' y='16.5' width='5' height='5' rx='1' transform='rotate(45 12 19)'/><rect x='2.5' y='9.5' width='5' height='5' rx='1' transform='rotate(45 5 12)'/><rect x='16.5' y='9.5' width='5' height='5' rx='1' transform='rotate(45 19 12)'/>",
 "dns": "<rect x='3' y='4' width='18' height='7' rx='2'/><rect x='3' y='13' width='18' height='7' rx='2'/><path d='M7 7.5h.01M7 16.5h.01'/>",
 "layers": "<path d='m12 3 9 5-9 5-9-5 9-5Z'/><path d='m3 13 9 5 9-5'/>",
 "bar_chart": "<path d='M5 20v-7M10 20V6M15 20v-10M20 20V9'/>",
 "data_usage": "<path d='M20.5 12a8.5 8.5 0 1 1-2.5-6'/><path d='M12 12 18 6'/>",
 "savings": "<path d='M4 13a7 6 0 0 1 13-2l3-1-1 4a6 6 0 0 1-2 4l-1 3h-3l-1-2H9l-1 2H5l1-3a6 6 0 0 1-2-5Z'/><circle cx='15' cy='10' r='.6' fill='currentColor'/>",
 "terminal": "<rect x='3' y='4' width='18' height='16' rx='2'/><path d='m7 9 3 3-3 3M13 15h4'/>",
 "shield_lock": "<path d='M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6l7-3Z'/><rect x='9.5' y='11' width='5' height='4' rx='1'/><path d='M10.5 11V9.5a1.5 1.5 0 0 1 3 0V11'/>",
 "security": "<path d='M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6l7-3Z'/><path d='m9.5 12 2 2 3.5-4'/>",
 "history": "<path d='M3.5 12a8.5 8.5 0 1 1 2.5 6'/><path d='M3.5 12H7M3.5 12l2-3.5M12 8v4l3 2'/>",
 "redeem": "<rect x='3' y='8' width='18' height='4'/><path d='M5 12v9h14v-9M12 8v13M12 8s-4.5 0-4.5-2.5S12 3 12 8Zm0 0s4.5 0 4.5-2.5S12 3 12 8Z'/>",
 "language": "<circle cx='12' cy='12' r='9'/><path d='M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18'/>",
 "notifications": "<path d='M18 16v-5a6 6 0 1 0-12 0v5l-2 3h16l-2-3Z'/><path d='M10 21a2.2 2.2 0 0 0 4 0'/>",
 "send": "<path d='m22 2-7 20-4-9-9-4Z'/><path d='M22 2 11 13'/>",
 "perm_media": "<rect x='3' y='5' width='18' height='14' rx='2'/><circle cx='9' cy='10' r='1.6'/><path d='m5 19 5-5 3 3 3-3 3 3'/>",
 "lan": "<rect x='9' y='3' width='6' height='6' rx='1'/><rect x='3' y='15' width='6' height='6' rx='1'/><rect x='15' y='15' width='6' height='6' rx='1'/><path d='M12 9v3M6 15v-3h12v3'/>",
 "extension": "<path d='M10 4a2 2 0 1 1 4 0h6v6a2 2 0 1 0 0 4v6h-6a2 2 0 1 1-4 0H4v-6a2 2 0 1 0 0-4V4h6Z'/>",
 "settings": "<circle cx='12' cy='12' r='3'/><path d='M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M18.7 5.3l-2.1 2.1M7.4 16.6l-2.1 2.1'/>",
 "data_array": "<path d='M8 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h2M16 4h2a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-2'/>",
 "brush": "<path d='m14 5 5 5L10 19H5v-5l9-9Z'/><path d='m12 7 5 5'/>",
 "record_voice_over": "<circle cx='10' cy='8' r='4'/><path d='M3 21c0-3.5 3-6 7-6M17 5a5 5 0 0 1 0 7M19.5 2.5a9 9 0 0 1 0 12'/>",
 "mic": "<rect x='9' y='3' width='6' height='11' rx='3'/><path d='M5 11a7 7 0 0 0 14 0M12 18v3'/>",
 "movie": "<rect x='3' y='5' width='18' height='14' rx='2'/><path d='M3 9h18M3 15h18M8 5v14M16 5v14'/>",
 "psychology": "<circle cx='12' cy='12' r='3'/><path d='M12 3a9 9 0 1 0 9 9'/>",
 "travel_explore": "<circle cx='11' cy='11' r='7'/><path d='m21 21-4.3-4.3M11 7l1.5 4L11 15l-1.5-4L11 7Z'/>",
}
def _ic(name):
    return ("<svg width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' "
            "stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round' style='flex:none'>"
            + _ICONS[name] + "</svg>")
def _row(href, icon, label, badge=None, active=False):
    st = ("display:flex;align-items:center;gap:8px;padding:6px 12px;border-radius:8px;"
          "text-decoration:none;font-size:13px;position:relative;margin-bottom:2px;")
    st += "background:#17181d;border:1px solid #26272e;color:#fff" if active else "border:1px solid transparent;color:#b8b8c0"
    bar = "<span style='position:absolute;left:-1px;top:20%;height:60%;width:3px;border-radius:2px;background:#3b82f6'></span>" if active else ""
    bd = (f"<span style='margin-left:auto;flex:none;border-radius:999px;padding:2px 6px;font-size:10px;"
          f"font-weight:600;background:#1d1e24;color:#8e8e97'>{badge}</span>") if badge else ""
    return f"<a href='{href}' style='{st}'>{bar}{_ic(icon)}<span style='flex:1'>{label}</span>{bd}</a>"
def _group(label, rows):
    return (f"<div style='padding-top:12px;margin-top:8px'><button onclick=\"var e=this.nextElementSibling;"
            f"e.style.display=e.style.display=='none'?'block':'none'\" style='display:flex;align-items:center;gap:6px;"
            f"padding:0 12px;margin-bottom:8px;background:none;border:0;cursor:pointer;color:rgba(154,154,163,.75);"
            f"font-size:12px;font-weight:600;letter-spacing:.05em;text-transform:uppercase'>{label}"
            f"<svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'><path d='m6 9 6 6 6-6'/></svg></button>"
            f"<div>{rows}</div></div>")
def sidebar_html(api_keys, active_conn, total_conn):
    main = "".join([
        _row("/dashboard/endpoint", "api", "Endpoint &amp; Kunci", str(api_keys) if api_keys else None),
        _row("/dashboard/providers", "dns", "Penyedia", f"{active_conn} / {total_conn}" if total_conn else None),
        _row("/dashboard/combos", "layers", "Combo &amp; Adaptor Vision"),
        _row("/dashboard/usage", "bar_chart", "Pemakaian"),
        _row("/dashboard/quota", "data_usage", "Pelacak Kuota"),
        _row("/dashboard/token-saver", "savings", "Penghemat Token"),
        _row("/dashboard/cli-tools", "terminal", "Alat CLI"),
    ])
    adv = "".join([
        _row("/dashboard/security", "shield_lock", "Keamanan"),
        _row("/dashboard/security-log", "security", "Log Keamanan"),
        _row("/dashboard/audit-log", "history", "Log Audit"),
        _row("/dashboard/free-tier", "redeem", "Paket Gratis"),
        _row("/dashboard/webexec", "language", "Eksekutor Web"),
        _row("/dashboard/webhooks", "notifications", "Webhook"),
        _row("/telegram-connect", "send", "Telegram Connect", active=True),
    ])
    media_children = "".join([
        _row("/dashboard/media-providers/embedding", "data_array", "Embedding"),
        _row("/dashboard/media-providers/image", "brush", "Teks ke Gambar"),
        _row("/dashboard/media-providers/tts", "record_voice_over", "Text To Speech"),
        _row("/dashboard/media-providers/stt", "mic", "Speech To Text"),
        _row("/dashboard/media-providers/video", "movie", "Video"),
        _row("/dashboard/media-providers/systemone", "psychology", "System One"),
        _row("/dashboard/media-providers/web", "travel_explore", "Web Fetch &amp; Search"),
    ])
    media = (f"<button onclick=\"var e=document.getElementById('media-kids');"
             f"e.style.display=e.style.display=='none'?'block':'none'\" style='display:flex;align-items:center;gap:8px;"
             f"width:100%;padding:6px 12px;border-radius:8px;background:none;border:1px solid transparent;cursor:pointer;"
             f"color:#b8b8c0;font-size:13px;text-align:left'>{_ic('perm_media')}<span style='flex:1'>Penyedia Media</span>"
             f"<svg width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'><path d='m6 9 6 6 6-6'/></svg></button>"
             f"<div id='media-kids' style='display:none;padding-left:16px'>{media_children}</div>")
    system = media + "".join([
        _row("/dashboard/proxy-pools", "lan", "Proxy Pool"),
        _row("/dashboard/skills", "extension", "Skill"),
        _row("/dashboard/console-log", "terminal", "Log Konsol"),
        _row("/dashboard/profile", "settings", "Pengaturan"),
    ])
    return (
      "<div id='drawer' onclick=\"if(event.target===this)this.style.display='none'\" "
      "style='display:none;position:fixed;inset:0;z-index:99;background:rgba(0,0,0,.5);backdrop-filter:blur(4px)'>"
      "<aside style='width:240px;max-width:85vw;height:100%;display:flex;flex-direction:column;overflow:hidden;"
      "background:#0d0e11;border-right:1px solid #23242a;box-sizing:border-box'>"
      "<div style='display:flex;align-items:center;gap:8px;padding:20px 24px 8px'>"
      "<span style='width:12px;height:12px;border-radius:50%;background:#FF5F56'></span>"
      "<span style='width:12px;height:12px;border-radius:50%;background:#FFBD2E'></span>"
      "<span style='width:12px;height:12px;border-radius:50%;background:#27C93F'></span></div>"
      "<div style='padding:16px 24px'><a href='/dashboard/endpoint' style='display:flex;align-items:center;gap:12px;text-decoration:none'>"
      "<span style='width:36px;height:36px;flex:none;border-radius:10px;background:#17181c;border:1px solid #26272e;"
      "display:flex;align-items:center;justify-content:center;overflow:hidden;padding:6px;box-sizing:border-box'>"
      "<img src='/telegram-logo.jpg' style='width:100%;height:100%;object-fit:contain'></span>"
      "<span style='min-width:0'><span style='display:block;font-size:16px;font-weight:600;letter-spacing:-.02em;color:#f5f5f7;line-height:1.35;white-space:nowrap;overflow:hidden;text-overflow:ellipsis'>Nexora 9RouterX</span>"
      "<span style='display:block;font-size:12px;color:#9a9aa3;line-height:1.25'>v1.8.1</span></span></a></div>"
      f"<nav style='flex:1;min-height:0;padding:8px 16px;overflow-y:auto'>{main}{_group('Fitur Lanjutan', adv)}{_group('Sistem', system)}</nav>"
      "<div style='padding:16px;padding-top:12px;border-top:1px solid #23242a'>"
      "<div style='margin-bottom:8px'><span style='display:inline-flex;align-items:center;gap:6px;border-radius:999px;"
      "border:1px solid #2c2d34;background:#141519;padding:4px 10px;font-family:monospace;font-size:11px;letter-spacing:.08em;color:#f5f5f7'>"
      "<span style='width:6px;height:6px;border-radius:50%;background:#30d158'></span>gateway · healthy</span></div>"
      "<div style='padding:10px;border-radius:10px;background:#141519;border:1px solid #23242a;display:flex;align-items:center;justify-content:space-between'>"
      f"<div><p style='margin:0;font-size:11px;color:#9a9aa3;text-transform:uppercase;letter-spacing:.05em'>Penyedia</p>"
      f"<p style='margin:2px 0 0;font-size:12px;font-weight:600;color:#f5f5f7'>{active_conn} <span style='color:#9a9aa3;font-weight:400'>/ {total_conn} aktif</span></p></div>"
      "<svg width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='#3b82f6' stroke-width='2'><circle cx='12' cy='12' r='9'/><circle cx='12' cy='12' r='3' fill='#3b82f6'/></svg></div>"
      "<p style='margin:8px 0 0;font-size:10px;line-height:1.25;color:#9a9aa3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis'>"
      "<a href='https://github.com/museplenger/9routerx' target='_blank' rel='noopener' style='color:inherit;text-decoration:none'>"
      "all source code port and modification by https://github.com/yanstd888/</a></p>"
      "</div></aside></div>")

def telegram_page(ids):
    api_keys = active_conn = total_conn = 0
    try:
        r = router()
        _c, conns = r.generic("GET", "/api/connections")
        if isinstance(conns, list):
            total_conn = len(conns)
            active_conn = sum(1 for x in conns if isinstance(x, dict) and x.get("isActive"))
        _c, keys = r.generic("GET", "/api/keys")
        if isinstance(keys, list): api_keys = len(keys)
        elif isinstance(keys, dict): api_keys = len(keys.get("keys", []))
    except Exception:
        pass
    return f"""<!doctype html><html lang=id><meta charset=utf-8>
<meta name=viewport content='width=device-width,initial-scale=1'>
<title>Nexora 9RouterX - Telegram Connect</title>
<style>body{{font-family:system-ui;background:#0e0f11;color:#f5f5f7;margin:0}}
main{{max-width:720px;margin:auto;padding:28px 20px 60px}}
.card{{background:#17181c;border:1px solid #26272e;border-radius:18px;padding:20px;margin:14px 0}}
.row{{display:flex;justify-content:space-between;gap:16px;padding:10px 0;border-bottom:1px solid #26272e}}
.mut{{color:#9a9aa3}}.ok{{color:#30d158}}
.btn{{display:inline-block;background:#ff7a00;color:#111;font-weight:700;padding:12px 18px;border-radius:12px;text-decoration:none}}
input{{width:100%;padding:12px;border-radius:10px;border:1px solid #333;background:#0e0f11;color:#fff;box-sizing:border-box}}
</style><main>
<div style='display:flex;align-items:center;gap:16px;margin-bottom:20px'>
<a href='#' onclick="document.getElementById('drawer').style.display='block';return false"
 style='color:#fff;text-decoration:none;font-size:26px;line-height:1'>&#9776;</a>
<span class=mut>Dasbor / Telegram Connect</span></div>
{sidebar_html(api_keys, active_conn, total_conn)}
<div style='display:flex;align-items:center;gap:14px'><img src=/telegram-logo.jpg width=56 style='border-radius:14px'>
<div><h1 style='margin:0'>Nexora 9RouterX</h1><div class=mut>Telegram Connect</div></div></div>
<div class=card><h2 style='margin-top:0'>Bot terhubung</h2>
<div class=row><span class=mut>Status</span><b class=ok>Aktif</b></div>
<div class=row><span class=mut>ID Telegram terdaftar</span><code>{ids}</code></div>
<div class=row><span class=mut>Bot token</span><code>tersimpan aman</code></div>
<div class=row><span class=mut>Connect</span><span>1x (terkunci)</span></div></div>
<div class=card><h3 style='margin-top:0'>Kelola dari Telegram</h3>
<p class=mut>Provider, model, proxy, API key, combo, test model, statistik, backup ZIP, dan ganti password, semua dari bot. Bot juga ngabarin otomatis kalau ada error baru.</p></div>
<p><a class=btn href='/dashboard'>Kembali ke Dasbor</a></p>
<div class=card><h3 style='margin-top:0'>Ganti token bot</h3><form method=post>
<p><input name=dashboard_password type=password placeholder='Password login dashboard' required></p>
<p><input name=bot_token placeholder='Token bot baru dari BotFather' required></p>
<input type=hidden name=allowed_ids value='{ids}'>
<button class=btn type=submit style='border:0;cursor:pointer'>Ganti token</button></form></div>
</main></html>"""


class Setup(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith("/logo.jpg"):
            body=open(os.path.join(BASE,"logo-nx.jpg"),"rb").read()
            self.send_response(200);self.send_header("Content-Type","image/jpeg");self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body);return
        if self.path.startswith("/inject.js"):
            body = open(os.path.join(BASE, "inject.js"), "rb").read()
            self.send_response(200); self.send_header("Content-Type", "application/javascript")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        cfg=load_conf()
        if cfg.get("bot_token"):
            ids=", ".join(str(x) for x in cfg.get("allowed_ids",[]))
            page = telegram_page(ids)
            body=page.encode()
        else:
            body = PAGE.encode()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(n).decode())
        pw = form.get("dashboard_password", [""])[0]
        # verifikasi password dashboard sebelum menyimpan apa pun
        try:
            r = Router(pw); c, _ = r.call("GET", "/api/provider-nodes")
            if c != 200: raise ValueError
        except Exception:
            body = b"Password dashboard salah."
            self.send_response(401); self.end_headers(); self.wfile.write(body); return
        ids = [int(x) for x in re.split(r"[\s,]+", form.get("allowed_ids", [""])[0]) if x.strip().isdigit()]
        save_conf({"dashboard_password": pw,
                   "bot_token": form.get("bot_token", [""])[0].strip(),
                   "allowed_ids": ids})
        body = "Bot tersimpan & aktif. Buka bot Telegram kamu, kirim /start.".encode()
        self.send_response(200); self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers(); self.wfile.write(body)


def watch_errors():
    last=None
    while True:
        time.sleep(300)
        try:
            cfg=load_conf()
            if not cfg.get("bot_token"): continue
            c,st=router().generic("GET","/api/usage/stats")
            err=st.get("totalErrors",0) if isinstance(st,dict) else 0
            if last is not None and err>last:
                for uid in cfg.get("allowed_ids",[]):
                    send(uid,f"🚨 <b>9RouterX ada error baru</b>\n<blockquote><b>Error total :</b> <code>{err}</code> (naik {err-last})\n<b>Request :</b> <code>{st.get('totalRequests',0)}</code></blockquote>\nCek menu 🧪 Test Model buat tahu provider mana yang bermasalah.")
            last=err
        except Exception as e:
            print("watch err",e)

if __name__ == "__main__":
    threading.Thread(target=poll, daemon=True).start()
    threading.Thread(target=watch_errors, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", 8095), Setup).serve_forever()
