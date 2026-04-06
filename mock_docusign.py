"""
Mock DocuSign Server — Realistic HTML UI (All Routes Fixed)
============================================================
Run: pip install flask flask-cors && python mock_docusign_server.py
Open: http://localhost:5000
Login: revops@thirutech.com / Demo@1234
"""

from flask import Flask, jsonify, request, render_template_string, redirect, session
from flask_cors import CORS
import base64, uuid, datetime

app = Flask(__name__)
app.secret_key = "docusign-poc-2026"
CORS(app)

envelopes    = {}
activity_log = []

ACCOUNT_ID = "ACME-CORP-001"
DEMO_USER  = {"email": "revops@thirutech.com", "password": "Demo@1234", "name": "Thiru Murugan"}

def now_iso():
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

def log_action(action, envelope_id=None, detail=""):
    activity_log.append({"timestamp": now_iso(), "action": action,
                          "envelopeId": envelope_id, "detail": detail})

# ─────────────────────────────────────────────
#  SHARED CSS
# ─────────────────────────────────────────────
CSS = """
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',Arial,sans-serif;background:#f0f4f9;color:#1e293b;min-height:100vh}
.navbar{background:linear-gradient(135deg,#0f2b5b,#1a4a9f);height:60px;display:flex;
  align-items:center;padding:0 28px;gap:16px;box-shadow:0 2px 12px rgba(0,0,0,.25)}
.n-logo{display:flex;align-items:center;gap:10px;text-decoration:none}
.n-icon{width:36px;height:36px;background:#fff;border-radius:8px;display:flex;
  align-items:center;justify-content:center;font-weight:900;color:#1a4a9f;font-size:15px}
.n-brand{color:#fff;font-size:19px;font-weight:800;letter-spacing:-.5px}
.n-sub{color:#93c5fd;font-size:11px;display:block;margin-top:1px}
.n-links{display:flex;gap:4px;margin-left:24px}
.n-link{color:rgba(255,255,255,.7);text-decoration:none;padding:6px 13px;
  border-radius:6px;font-size:13px;transition:all .15s}
.n-link:hover,.n-link.active{background:rgba(255,255,255,.18);color:#fff;font-weight:600}
.n-right{margin-left:auto;display:flex;align-items:center;gap:12px}
.n-avatar{width:32px;height:32px;background:#3b82f6;border-radius:50%;display:flex;
  align-items:center;justify-content:center;color:#fff;font-weight:700;font-size:12px}
.n-user{color:rgba(255,255,255,.8);font-size:13px}
.n-out{color:#93c5fd;font-size:12px;text-decoration:none}
.n-out:hover{color:#fff}
.wrap{max-width:1160px;margin:0 auto;padding:32px 24px}
.ph{margin-bottom:24px}
.pt{font-size:22px;font-weight:700;color:#1a2744}
.ps{font-size:13px;color:#64748b;margin-top:4px}
.card{background:#fff;border-radius:12px;padding:22px;
  box-shadow:0 1px 4px rgba(0,0,0,.07),0 4px 16px rgba(0,0,0,.04);margin-bottom:18px}
.ct{font-size:13px;font-weight:600;color:#374151;margin-bottom:14px;
  display:flex;align-items:center;gap:8px}
.btn{display:inline-flex;align-items:center;gap:7px;padding:9px 20px;border:none;
  border-radius:8px;font-size:13px;font-weight:600;cursor:pointer;
  transition:all .18s;text-decoration:none}
.bp{background:linear-gradient(135deg,#1a4a9f,#2563eb);color:#fff}
.bp:hover{transform:translateY(-1px);box-shadow:0 4px 14px rgba(37,99,235,.4)}
.bs{background:linear-gradient(135deg,#15803d,#22c55e);color:#fff}
.bs:hover{transform:translateY(-1px);box-shadow:0 4px 14px rgba(34,197,94,.35)}
.bd{background:linear-gradient(135deg,#dc2626,#ef4444);color:#fff}
.bg{background:#f1f5f9;color:#475569;border:1px solid #e2e8f0}
.bg:hover{background:#e2e8f0}
.btn:disabled{opacity:.5;cursor:not-allowed;transform:none!important}
.bsm{padding:6px 13px;font-size:12px}
.brow{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}
.badge{display:inline-block;padding:3px 11px;border-radius:20px;
  font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.3px}
.b-sent{background:#dbeafe;color:#1d4ed8}
.b-completed{background:#dcfce7;color:#166534}
.b-voided{background:#fee2e2;color:#991b1b}
.b-pending{background:#fef9c3;color:#854d0e}
.b-delivered{background:#e0e7ff;color:#4338ca}
table{width:100%;border-collapse:collapse;font-size:13px}
th{background:#f8fafc;padding:11px 14px;text-align:left;font-size:11px;
  text-transform:uppercase;letter-spacing:.5px;color:#64748b;border-bottom:2px solid #e2e8f0}
td{padding:13px 14px;border-bottom:1px solid #f1f5f9;color:#374151}
tr:hover td{background:#fafbff}
.etd{text-align:center;padding:40px;color:#94a3b8;font-style:italic}
.fg{display:flex;flex-direction:column;gap:5px}
.gg{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.gf{grid-column:1/-1}
label{font-size:12px;font-weight:500;color:#374151}
input,select,textarea{padding:9px 13px;border:1.5px solid #e2e8f0;border-radius:8px;
  font-size:13px;color:#1e293b;outline:none;transition:border-color .15s;
  font-family:inherit;background:#fff;width:100%}
input:focus,select:focus,textarea:focus{border-color:#3b82f6;
  box-shadow:0 0 0 3px rgba(59,130,246,.1)}
textarea{resize:vertical;min-height:80px}
.alert{padding:13px 16px;border-radius:9px;font-size:13px;margin-bottom:14px;
  display:flex;gap:9px;align-items:flex-start}
.a-info{background:#eff6ff;border:1px solid #bfdbfe;color:#1d4ed8}
.a-ok{background:#f0fdf4;border:1px solid #bbf7d0;color:#166534}
.a-warn{background:#fffbeb;border:1px solid #fde68a;color:#92400e}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:22px}
.sc{background:#fff;border-radius:12px;padding:18px 22px;
  box-shadow:0 1px 4px rgba(0,0,0,.06);border-left:4px solid transparent}
.sc.bl{border-left-color:#3b82f6}.sc.gr{border-left-color:#22c55e}
.sc.yl{border-left-color:#f59e0b}.sc.rd{border-left-color:#ef4444}
.sv{font-size:30px;font-weight:800;color:#1a2744}
.sl{font-size:12px;color:#64748b;margin-top:3px}
.si{font-size:26px;float:right;margin-top:-2px}
.spin{display:inline-block;width:14px;height:14px;border:2px solid rgba(255,255,255,.35);
  border-top-color:#fff;border-radius:50%;animation:sp .6s linear infinite}
@keyframes sp{to{transform:rotate(360deg)}}
.divider{height:1px;background:#f1f5f9;margin:16px 0}
</style>
"""

# ─────────────────────────────────────────────
#  PAGE: LOGIN
# ─────────────────────────────────────────────
def render_login(error=False):
    err_html = '<div style="background:#fee2e2;border:1px solid #fecaca;border-radius:8px;padding:10px 14px;font-size:13px;color:#991b1b;margin-bottom:14px">❌ Invalid email or password.</div>' if error else ''
    return CSS + f"""
<style>
body{{background:linear-gradient(135deg,#0f2b5b,#1e40af,#0f2b5b);
  display:flex;align-items:center;justify-content:center;min-height:100vh}}
.lw{{width:100%;max-width:420px;padding:20px}}
.lc{{background:#fff;border-radius:16px;padding:38px 38px 32px;
  box-shadow:0 24px 64px rgba(0,0,0,.35)}}
.ll{{display:flex;align-items:center;gap:12px;margin-bottom:28px;justify-content:center}}
.li{{width:42px;height:42px;background:linear-gradient(135deg,#1a4a9f,#3b82f6);
  border-radius:10px;display:flex;align-items:center;justify-content:center;
  color:#fff;font-weight:900;font-size:18px}}
.lt{{font-size:24px;font-weight:800;color:#0f2b5b;letter-spacing:-1px}}
.hint{{background:#eff6ff;border:1px solid #bfdbfe;border-radius:8px;
  padding:9px 13px;font-size:12px;color:#1d4ed8;margin-bottom:18px}}
.lbtn{{width:100%;padding:13px;background:linear-gradient(135deg,#1a4a9f,#2563eb);
  color:#fff;border:none;border-radius:9px;font-size:15px;font-weight:700;
  cursor:pointer;transition:all .2s;margin-top:6px;display:flex;
  align-items:center;justify-content:center;gap:8px}}
.lbtn:hover{{transform:translateY(-1px);box-shadow:0 6px 20px rgba(37,99,235,.4)}}
.sso{{display:flex;align-items:center;justify-content:center;gap:10px;
  width:100%;padding:10px;background:#f8fafc;border:1.5px solid #e2e8f0;
  border-radius:9px;font-size:13px;font-weight:600;color:#374151;
  cursor:pointer;transition:all .15s;text-decoration:none;margin-top:8px}}
.sso:hover{{background:#f1f5f9}}
.ldiv{{text-align:center;color:#94a3b8;font-size:12px;margin:14px 0;
  position:relative}}
.ldiv::before,.ldiv::after{{content:'';position:absolute;top:50%;
  width:40%;height:1px;background:#e2e8f0}}
.ldiv::before{{left:0}}.ldiv::after{{right:0}}
</style>
<div class="lw">
  <div style="text-align:center;margin-bottom:20px;color:rgba(255,255,255,.5);font-size:13px">
    Secure Electronic Signature Platform
  </div>
  <div class="lc">
    <div class="ll">
      <div class="li">DS</div>
      <div class="lt">DocuSign</div>
    </div>
    <div style="text-align:center;font-size:20px;font-weight:700;color:#1a2744;margin-bottom:4px">Welcome back</div>
    <div style="text-align:center;font-size:13px;color:#64748b;margin-bottom:22px">Sign in to your account</div>
    <div class="hint">🔑 <b>Demo:</b> revops@thirutech.com &nbsp;/&nbsp; Demo@1234</div>
    {err_html}
    <form method="POST" action="/login" onsubmit="go(this)">
      <div class="fg" style="margin-bottom:14px">
        <label>Email Address</label>
        <input type="email" name="email" value="revops@thirutech.com" required>
      </div>
      <div class="fg" style="margin-bottom:14px">
        <label>Password</label>
        <input type="password" name="password" value="Demo@1234" required>
      </div>
      <button type="submit" class="lbtn" id="lb">Sign In →</button>
    </form>
    <div class="ldiv">or</div>
    <a href="#" class="sso">
      <svg width="16" height="16" viewBox="0 0 18 18">
        <path fill="#4285F4" d="M17.64 9.2c0-.637-.057-1.251-.164-1.84H9v3.481h4.844c-.209 1.125-.843 2.078-1.796 2.716v2.259h2.908C16.658 14.092 17.64 11.784 17.64 9.2z"/>
        <path fill="#34A853" d="M9 18c2.43 0 4.467-.806 5.956-2.184l-2.908-2.259c-.806.54-1.837.86-3.048.86-2.344 0-4.328-1.584-5.036-3.711H.957v2.332A8.997 8.997 0 0 0 9 18z"/>
        <path fill="#FBBC05" d="M3.964 10.71A5.41 5.41 0 0 1 3.682 9c0-.593.102-1.17.282-1.71V4.958H.957A8.996 8.996 0 0 0 0 9c0 1.452.348 2.827.957 4.042l3.007-2.332z"/>
        <path fill="#EA4335" d="M9 3.58c1.321 0 2.508.454 3.44 1.345l2.582-2.58C13.463.891 11.426 0 9 0A8.997 8.997 0 0 0 .957 4.958L3.964 6.29C4.672 4.163 6.656 3.58 9 3.58z"/>
      </svg>
      Continue with Google SSO
    </a>
    <div style="text-align:center;font-size:11px;color:#94a3b8;margin-top:16px">
      © 2026 Thiru Technologies POC · DocuSign Mock
    </div>
  </div>
</div>
<script>
function go(f){{
  const b=document.getElementById('lb');
  b.innerHTML='<span class="spin"></span> Signing in…';b.disabled=true;
}}
</script>
"""

# ─────────────────────────────────────────────
#  NAVBAR HELPER
# ─────────────────────────────────────────────
def navbar(active="home"):
    u = session.get("user", DEMO_USER)
    nm = u.get("name","User"); parts = nm.split()
    ini = (parts[0][0]+parts[-1][0]).upper() if len(parts)>1 else nm[:2].upper()
    links = [("home","/portal","🏠 Home"),("send","/portal/send","📤 Send"),
             ("envelopes","/portal/envelopes","📋 Manage"),("activity","/portal/activity","📜 Activity")]
    nav_html = "".join(f'<a href="{u}" class="n-link {"active" if k==active else ""}">{lbl}</a>'
                       for k,u,lbl in links)
    return f"""
<nav class="navbar">
  <a class="n-logo" href="/portal">
    <div class="n-icon">DS</div>
    <div><span class="n-brand">DocuSign</span><span class="n-sub">eSignature</span></div>
  </a>
  <div class="n-links">{nav_html}</div>
  <div class="n-right">
    <span class="n-user">{nm}</span>
    <div class="n-avatar">{ini}</div>
    <a href="/logout" class="n-out">Sign Out</a>
  </div>
</nav>"""

# ─────────────────────────────────────────────
#  PAGE: DASHBOARD
# ─────────────────────────────────────────────
def render_dashboard():
    envs = list(envelopes.values())
    total = len(envs)
    sent  = sum(1 for e in envs if e["status"]=="sent")
    comp  = sum(1 for e in envs if e["status"]=="completed")
    void  = sum(1 for e in envs if e["status"]=="voided")

    rows = ""
    for env in list(reversed(envs))[:6]:
        sig = env.get("recipients",{}).get("signers",[{}])[0]
        rows += f"""<tr>
          <td style="font-weight:500;max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{env.get('subject','—')}</td>
          <td style="font-size:12px">{sig.get('name','—')}<br><span style="color:#94a3b8">{sig.get('email','')}</span></td>
          <td><span class="badge b-{env['status']}">{env['status']}</span></td>
          <td style="font-size:12px;color:#64748b">{env['createdDateTime'][:10]}</td>
          <td><a href="/portal/envelope/{env['envelopeId']}" class="btn bg bsm">View</a></td>
        </tr>"""

    empty = "" if rows else '<tr><td colspan="5" class="etd">📭 No envelopes yet. <a href="/portal/send" style="color:#3b82f6">Send your first one!</a></td></tr>'

    u = session.get("user", DEMO_USER)
    nm = u.get("name","User"); parts = nm.split()
    ini = (parts[0][0]+parts[-1][0]).upper() if len(parts)>1 else nm[:2].upper()
    hour = datetime.datetime.now().hour
    greeting = "morning" if hour<12 else "afternoon" if hour<17 else "evening"

    return CSS + navbar("home") + f"""
<div class="wrap">
  <div class="ph">
    <div class="pt">Good {greeting}, {parts[0]}! 👋</div>
    <div class="ps">{datetime.datetime.now().strftime("%B %d, %Y")} · Thiru Technologies Pvt. Ltd.</div>
  </div>
  <div class="stats">
    <div class="sc bl"><div class="si">📨</div><div class="sv">{total}</div><div class="sl">Total Envelopes</div></div>
    <div class="sc yl"><div class="si">⏳</div><div class="sv">{sent}</div><div class="sl">Awaiting Signature</div></div>
    <div class="sc gr"><div class="si">✅</div><div class="sv">{comp}</div><div class="sl">Completed</div></div>
    <div class="sc rd"><div class="si">🚫</div><div class="sv">{void}</div><div class="sl">Voided</div></div>
  </div>
  <div style="display:grid;grid-template-columns:2fr 1fr;gap:18px">
    <div class="card">
      <div class="ct">📋 Recent Envelopes
        <a href="/portal/send" class="btn bp bsm" style="margin-left:auto">＋ New</a>
      </div>
      <table>
        <thead><tr><th>Subject</th><th>Recipient</th><th>Status</th><th>Date</th><th></th></tr></thead>
        <tbody>{rows}{empty}</tbody>
      </table>
      <div style="margin-top:12px;text-align:right">
        <a href="/portal/envelopes" style="font-size:12px;color:#3b82f6">View all →</a>
      </div>
    </div>
    <div>
      <div class="card">
        <div class="ct">⚡ Quick Actions</div>
        <div style="display:flex;flex-direction:column;gap:9px">
          <a href="/portal/send"              class="btn bp">📤 Send Envelope</a>
          <a href="/portal/sign-demo"         class="btn bs">✍️ Sign a Document</a>
          <a href="/portal/envelopes"         class="btn bg">📋 All Envelopes</a>
          <a href="/portal/activity"          class="btn bg">📜 Audit Log</a>
        </div>
      </div>
      <div class="card">
        <div class="ct">🔒 Account</div>
        <div style="font-size:12px;line-height:2;color:#475569">
          <b>Company:</b> Thiru Technologies<br>
          <b>Plan:</b> Enterprise<br>
          <b>Account ID:</b> <code style="color:#7c3aed;font-size:11px">{ACCOUNT_ID}</code><br>
          <b>Env:</b> <span style="color:#f59e0b">Sandbox POC</span><br>
          <b>API:</b> v2.1
        </div>
      </div>
    </div>
  </div>
</div>
"""

# ─────────────────────────────────────────────
#  PAGE: SEND
# ─────────────────────────────────────────────
def render_send():
    return CSS + navbar("send") + """
<div class="wrap" style="max-width:820px">
  <div class="ph"><div class="pt">📤 Send for Signature</div>
    <div class="ps">Create and send a new envelope</div></div>

  <!-- Progress bar -->
  <div style="display:flex;align-items:center;margin-bottom:28px">
    """ + "".join(f"""
    <div style="flex:1;display:flex;flex-direction:column;align-items:center;position:relative">
      {"" if i==3 else '<div style="position:absolute;top:14px;left:55%;width:90%;height:2px;background:' + ('#22c55e' if i<1 else '#e2e8f0') + ';z-index:0"></div>'}
      <div style="width:28px;height:28px;border-radius:50%;display:flex;align-items:center;
        justify-content:center;font-size:12px;font-weight:700;z-index:1;position:relative;
        background:{'#22c55e' if i<1 else '#2563eb' if i==1 else '#f1f5f9'};
        color:{'#fff' if i<=1 else '#94a3b8'};
        border:2px solid {'#22c55e' if i<1 else '#2563eb' if i==1 else '#e2e8f0'};
        {'box-shadow:0 0 0 4px rgba(37,99,235,.15)' if i==1 else ''}">{
        '✓' if i<1 else str(i+1)}</div>
      <div style="font-size:11px;color:#64748b;margin-top:5px">{lbl}</div>
    </div>""" for i,lbl in enumerate(["Prepare","Recipients","Review","Send"])) + """
  </div>

  <div class="card">
    <div class="ct">📧 Email Details</div>
    <div class="gg">
      <div class="fg gf"><label>Email Subject *</label>
        <input id="subj" value="Please sign: Master Service Agreement — Thiru Technologies"></div>
      <div class="fg gf"><label>Message</label>
        <textarea id="msg">Dear Sir/Madam,\n\nPlease review and sign the attached Service Agreement at your earliest convenience.\n\nKind regards,\nRevOps Team — Thiru Technologies</textarea></div>
    </div>
  </div>

  <div class="card">
    <div class="ct">👤 Recipient</div>
    <div class="gg">
      <div class="fg"><label>Full Name *</label><input id="rn" value="Ramesh Kumar"></div>
      <div class="fg"><label>Email *</label><input id="re" value="procurement@acmecorp.com"></div>
      <div class="fg"><label>Role</label><input id="rr" value="Procurement Head"></div>
      <div class="fg"><label>Signing Order</label>
        <select id="ro"><option value="1">1 — First</option><option value="2">2 — Second</option></select>
      </div>
    </div>
  </div>

  <div class="card">
    <div class="ct">📄 Document</div>
    <div class="gg">
      <div class="fg"><label>Document Name</label><input id="dn" value="Service_Agreement_v3.2.pdf"></div>
      <div class="fg"><label>Type</label>
        <select><option>PDF Document</option><option>Word Document</option></select></div>
    </div>
    <div style="margin-top:14px;border:2px dashed #e2e8f0;border-radius:10px;
      padding:28px;text-align:center;color:#94a3b8;cursor:pointer;transition:all .2s"
      onmouseover="this.style.borderColor='#3b82f6'" onmouseout="this.style.borderColor='#e2e8f0'">
      <div style="font-size:36px;margin-bottom:8px">📂</div>
      <div style="font-size:13px;font-weight:600;color:#475569">Drop PDF here or click to upload</div>
      <div style="font-size:12px;margin-top:4px">PDF, DOC up to 25MB</div>
      <div style="margin-top:10px;display:inline-block;background:#f1f5f9;
        border-radius:8px;padding:7px 16px;font-size:12px;font-weight:500;color:#374151">
        📎 Service_Agreement_v3.2.pdf (mock)
      </div>
    </div>
  </div>

  <div class="brow">
    <a href="/portal" class="btn bg">← Cancel</a>
    <button class="btn bp" onclick="sendEnv()" id="sendBtn">📤 Send for Signature</button>
  </div>
  <div id="result" style="margin-top:18px"></div>
</div>

<script>
async function sendEnv(){
  const btn=document.getElementById('sendBtn');
  btn.disabled=true; btn.innerHTML='<span class="spin"></span> Sending…';
  const body={
    emailSubject:document.getElementById('subj').value,
    emailBlurb:document.getElementById('msg').value, status:'sent',
    documents:[{documentId:'1',name:document.getElementById('dn').value,
      documentBase64:btoa('Mock PDF — Service Agreement v3.2'),fileExtension:'pdf'}],
    recipients:{signers:[{recipientId:'1',
      name:document.getElementById('rn').value,
      email:document.getElementById('re').value,
      roleName:document.getElementById('rr').value,
      routingOrder:document.getElementById('ro').value}]}
  };
  const r=await fetch('/docusign/accounts/ACME-CORP-001/envelopes',
    {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const d=await r.json();
  btn.disabled=false; btn.innerHTML='📤 Send for Signature';
  const el=document.getElementById('result');
  if(r.ok){
    const nm=encodeURIComponent(document.getElementById('rn').value);
    const em=encodeURIComponent(document.getElementById('re').value);
    el.innerHTML=`<div class="alert a-ok">
      ✅ <b>Envelope sent!</b> ID: <code style="color:#7c3aed">${d.envelopeId}</code>
      &nbsp;<span class="badge b-sent">sent</span>
      <div class="brow" style="margin-top:12px">
        <a href="/portal/envelope/${d.envelopeId}" class="btn bp bsm">View Envelope →</a>
        <a href="/docusign/sign?envelopeId=${d.envelopeId}&name=${nm}&email=${em}"
           target="_blank" class="btn bs bsm">✍️ Sign Now</a>
        <a href="/portal" class="btn bg bsm">Dashboard</a>
      </div></div>`;
  } else {
    el.innerHTML=`<div class="alert a-warn">❌ ${JSON.stringify(d)}</div>`;
  }
}
</script>
"""

# ─────────────────────────────────────────────
#  PAGE: ALL ENVELOPES
# ─────────────────────────────────────────────
def render_envelopes():
    rows = ""
    for env in reversed(list(envelopes.values())):
        sig = env.get("recipients",{}).get("signers",[{}])[0]
        sign_btn = f'<a href="/docusign/sign?envelopeId={env["envelopeId"]}&name={sig.get("name","")}&email={sig.get("email","")}" class="btn bs bsm">✍️ Sign</a>' if env["status"] not in ["completed","voided"] else ""
        comp_dt = env.get("completedDateTime","")
        comp_dt = comp_dt[:10] if comp_dt else "—"
        rows += f"""<tr>
          <td><code style="font-size:11px;color:#7c3aed">{env['envelopeId']}</code></td>
          <td style="max-width:180px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:500">{env.get('subject','—')}</td>
          <td style="font-size:12px">{sig.get('name','—')}<br><span style="color:#94a3b8;font-size:11px">{sig.get('email','')}</span></td>
          <td><span class="badge b-{env['status']}">{env['status']}</span></td>
          <td style="font-size:12px;color:#64748b">{env['createdDateTime'][:10]}</td>
          <td style="font-size:12px;color:#64748b">{comp_dt}</td>
          <td><div style="display:flex;gap:6px">
            <a href="/portal/envelope/{env['envelopeId']}" class="btn bg bsm">View</a>
            {sign_btn}
          </div></td>
        </tr>"""
    empty = "" if rows else '<tr><td colspan="7" class="etd">📭 No envelopes. <a href="/portal/send" style="color:#3b82f6">Send one!</a></td></tr>'
    return CSS + navbar("envelopes") + f"""
<div class="wrap">
  <div style="display:flex;align-items:center;gap:14px;margin-bottom:22px">
    <div class="pt">📋 Manage Envelopes</div>
    <a href="/portal/send" class="btn bp bsm" style="margin-left:auto">＋ New Envelope</a>
  </div>
  <div class="card">
    <table>
      <thead><tr><th>Envelope ID</th><th>Subject</th><th>Recipient</th>
        <th>Status</th><th>Created</th><th>Completed</th><th>Actions</th></tr></thead>
      <tbody>{rows}{empty}</tbody>
    </table>
  </div>
</div>
"""

# ─────────────────────────────────────────────
#  PAGE: ENVELOPE DETAIL
# ─────────────────────────────────────────────
def render_envelope_detail(env_id):
    env = envelopes.get(env_id)
    if not env:
        return CSS + navbar() + f'<div class="wrap"><div class="alert a-warn">❌ Envelope <code>{env_id}</code> not found. <a href="/portal/envelopes">Back</a></div></div>'

    sig  = env.get("recipients",{}).get("signers",[{}])[0]
    docs = env.get("documents",[])

    stages = [("Created","done"),("Sent","done"),
              ("Delivered","done" if env["status"] in ["delivered","completed"] else "idle"),
              ("Signed","done" if env["status"]=="completed" else "active" if env["status"]=="sent" else "idle"),
              ("Complete","done" if env["status"]=="completed" else "idle")]

    step_html = ""
    for i,(lbl,state) in enumerate(stages):
        num = "✓" if state=="done" else str(i+1)
        bg  = "#22c55e" if state=="done" else "#2563eb" if state=="active" else "#f1f5f9"
        col = "#fff" if state in ["done","active"] else "#94a3b8"
        brd = bg
        shadow = "box-shadow:0 0 0 4px rgba(37,99,235,.15);" if state=="active" else ""
        connector = "" if i==len(stages)-1 else f'<div style="position:absolute;top:14px;left:55%;width:90%;height:2px;background:{"#22c55e" if state=="done" else "#e2e8f0"};z-index:0"></div>'
        step_html += f"""
        <div style="flex:1;display:flex;flex-direction:column;align-items:center;position:relative">
          {connector}
          <div style="width:28px;height:28px;border-radius:50%;background:{bg};color:{col};
            border:2px solid {brd};{shadow}display:flex;align-items:center;justify-content:center;
            font-size:12px;font-weight:700;z-index:1;position:relative">{num}</div>
          <div style="font-size:11px;color:#64748b;margin-top:5px">{lbl}</div>
        </div>"""

    doc_rows = "".join(f"""
      <div style="display:flex;align-items:center;gap:14px;padding:11px;
        background:#f8fafc;border-radius:9px;margin-bottom:8px">
        <div style="font-size:28px">📄</div>
        <div style="flex:1">
          <div style="font-weight:600;font-size:13px">{d.get('name','Document')}</div>
          <div style="font-size:11px;color:#64748b">PDF · ID: {d.get('documentId','1')}</div>
        </div>
        {'<a href="/docusign/accounts/' + env["accountId"] + '/envelopes/' + env_id + '/documents/combined" class="btn bp bsm">⬇️ Download</a>' if env["status"]=="completed" else ""}
      </div>""" for d in docs) or '<div style="color:#94a3b8;font-style:italic;font-size:13px">No documents attached</div>'

    sign_btn = f'<a href="/docusign/sign?envelopeId={env_id}&name={sig.get("name","")}&email={sig.get("email","")}" class="btn bs">✍️ Sign Document</a>' if env["status"] not in ["completed","voided"] else ""
    dl_btn   = f'<a href="/docusign/accounts/{env["accountId"]}/envelopes/{env_id}/documents/combined" class="btn bp">⬇️ Download PDF</a>' if env["status"]=="completed" else ""

    return CSS + navbar("envelopes") + f"""
<div class="wrap" style="max-width:900px">
  <div style="display:flex;align-items:center;gap:14px;margin-bottom:26px">
    <a href="/portal/envelopes" style="color:#64748b;text-decoration:none;font-size:13px">← Envelopes</a>
    <div class="pt" style="margin:0">Envelope Details</div>
    <span class="badge b-{env['status']}" style="font-size:12px;padding:4px 13px">{env['status']}</span>
  </div>

  <div class="card">
    <div class="ct">🔄 Signing Progress</div>
    <div style="display:flex;align-items:center;padding:8px 0">{step_html}</div>
  </div>

  <div style="display:grid;grid-template-columns:1fr 1fr;gap:18px">
    <div class="card">
      <div class="ct">📋 Envelope Info</div>
      <div style="font-size:13px;line-height:1.9;color:#374151">
        <div><b>ID:</b> <code style="font-size:11px;color:#7c3aed">{env['envelopeId']}</code></div>
        <div><b>Subject:</b> {env.get('subject','—')}</div>
        <div><b>Status:</b> <span class="badge b-{env['status']}">{env['status']}</span></div>
        <div><b>Created:</b> {env['createdDateTime']}</div>
        <div><b>Completed:</b> {env.get('completedDateTime') or '—'}</div>
        <div><b>Account:</b> {env.get('accountId','—')}</div>
      </div>
    </div>
    <div class="card">
      <div class="ct">👥 Recipients</div>
      <div style="background:#f8fafc;border-radius:9px;padding:13px">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px">
          <div style="width:34px;height:34px;background:#dbeafe;border-radius:50%;
            display:flex;align-items:center;justify-content:center;
            font-weight:700;color:#1d4ed8;font-size:13px">{sig.get('name','?')[0].upper()}</div>
          <div>
            <div style="font-weight:600;font-size:13px">{sig.get('name','—')}</div>
            <div style="font-size:11px;color:#64748b">{sig.get('email','—')}</div>
          </div>
          <span class="badge b-{sig.get('status','sent')}" style="margin-left:auto">{sig.get('status','sent')}</span>
        </div>
        <div style="font-size:11px;color:#64748b">
          Routing: {sig.get('routingOrder','1')} · Sent: {sig.get('sentDateTime','—')[:10]}
        </div>
      </div>
    </div>
  </div>

  <div class="card">
    <div class="ct">📄 Documents</div>
    {doc_rows}
  </div>

  <div class="brow">{sign_btn}{dl_btn}
    <a href="/portal/envelopes" class="btn bg">← Back</a>
  </div>
</div>
"""

# ─────────────────────────────────────────────
#  PAGE: CONTRACT SIGNING
# ─────────────────────────────────────────────
def render_sign_page(env_id, signer_name, signer_email, return_url):
    env    = envelopes.get(env_id, {})
    signed = env.get("status") == "completed"
    parts  = signer_name.split()
    ini    = (parts[0][0]+parts[-1][0]).upper() if len(parts)>1 else signer_name[:2].upper()
    sig_class   = "sig-done"  if signed else "sig-empty"
    sig_text    = signer_name if signed else ""
    sig_placeholder = "" if signed else "🖊️ Click here to sign"

    return CSS + f"""
<style>
.sign-wrap{{display:grid;grid-template-columns:1fr 360px;min-height:calc(100vh - 60px)}}
.doc-pane{{background:#fff;overflow-y:auto;padding:44px 52px;border-right:1px solid #e2e8f0}}
.side-pane{{background:#f8fafc;padding:24px;overflow-y:auto}}
.ct2{{font-size:13px;font-weight:700;color:#1a3c6e;border-bottom:1px solid #e2e8f0;
  padding:5px 0;margin:22px 0 12px;text-transform:uppercase;letter-spacing:.4px}}
.party-g{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:18px}}
.party-b{{background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;
  padding:12px;font-size:12px;line-height:1.75}}
.party-b b{{display:block;font-size:10px;text-transform:uppercase;letter-spacing:.5px;
  color:#64748b;margin-bottom:5px}}
.ctbl{{width:100%;border-collapse:collapse;font-size:12px;margin:12px 0}}
.ctbl th{{background:#1a3c6e;color:#fff;padding:7px 11px;text-align:left}}
.ctbl td{{padding:7px 11px;border-bottom:1px solid #e2e8f0}}
.ctbl tr:nth-child(even) td{{background:#f9fafb}}
.tr{{font-weight:700;background:#eef2ff!important}}
.ai-box{{background:#fffbeb;border-left:4px solid #f59e0b;border-radius:0 8px 8px 0;
  padding:12px 14px;margin:18px 0;font-size:12px}}
.sig-grid{{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:44px}}
.sig-label{{font-size:11px;color:#64748b;margin-bottom:8px}}
.sig-empty{{border:2px dashed #3b82f6;border-radius:8px;padding:14px;
  text-align:center;cursor:pointer;background:#f8fbff;min-height:72px;
  display:flex;align-items:center;justify-content:center;
  color:#94a3b8;font-style:italic;font-size:13px;transition:all .2s}}
.sig-empty:hover{{background:#eff6ff;border-color:#1d4ed8;color:#1d4ed8}}
.sig-done{{border:2px solid #22c55e;border-radius:8px;padding:14px;
  background:#f0fdf4;min-height:72px;display:flex;align-items:center;
  justify-content:center;color:#166534;font-family:Georgia,serif;
  font-size:22px;font-weight:bold}}
.sig-provider{{border:2px solid #22c55e;border-radius:8px;padding:14px;
  background:#f0fdf4;min-height:72px;display:flex;align-items:center;
  justify-content:center;color:#166534;font-family:Georgia,serif;
  font-size:22px;font-weight:bold}}
.chk-item{{display:flex;align-items:center;gap:9px;font-size:13px;padding:5px 0}}
.chk-dot{{width:20px;height:20px;border-radius:50%;border:2px solid #e2e8f0;flex-shrink:0;
  display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:700}}
.cd{{background:#22c55e;border-color:#22c55e;color:#fff}}
.ca{{background:#2563eb;border-color:#2563eb;color:#fff;animation:pulse 2s infinite}}
.ci{{background:#f1f5f9;color:#94a3b8}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.5}}}}
.sign-btn{{width:100%;padding:13px;font-size:14px;font-weight:700;
  background:linear-gradient(135deg,#15803d,#22c55e);color:#fff;border:none;
  border-radius:9px;cursor:pointer;transition:all .2s;display:flex;
  align-items:center;justify-content:center;gap:8px;margin-top:14px}}
.sign-btn:hover:not(:disabled){{transform:translateY(-1px);box-shadow:0 6px 18px rgba(34,197,94,.4)}}
.sign-btn:disabled{{background:#94a3b8;cursor:not-allowed;transform:none}}
.decline-btn{{width:100%;padding:10px;background:#fff;border:1.5px solid #e2e8f0;
  border-radius:9px;font-size:13px;font-weight:600;color:#64748b;cursor:pointer;
  transition:all .15s;margin-top:7px}}
.decline-btn:hover{{background:#fee2e2;border-color:#fca5a5;color:#dc2626}}
.modal{{display:none;position:fixed;inset:0;background:rgba(0,0,0,.55);
  z-index:1000;align-items:center;justify-content:center}}
.modal.show{{display:flex}}
.modal-box{{background:#fff;border-radius:18px;padding:50px 42px;max-width:460px;
  width:90%;text-align:center;animation:pop .3s ease;
  box-shadow:0 24px 64px rgba(0,0,0,.3)}}
@keyframes pop{{from{{transform:scale(.8);opacity:0}}to{{transform:scale(1);opacity:1}}}}
</style>

<nav class="navbar">
  <a class="n-logo" href="#">
    <div class="n-icon">DS</div>
    <div><span class="n-brand">DocuSign</span><span class="n-sub">eSignature</span></div>
  </a>
  <div style="margin-left:20px;color:rgba(255,255,255,.65);font-size:13px">
    Secure Signing Session
  </div>
  <div class="n-right">
    <span style="color:rgba(255,255,255,.6);font-size:12px">🔒 256-bit Encrypted</span>
    <div class="n-avatar">{ini}</div>
    <span class="n-user">{signer_name}</span>
  </div>
</nav>

<div class="sign-wrap">
  <!-- Document -->
  <div class="doc-pane">
    <div style="text-align:center;border-bottom:3px solid #1a3c6e;padding-bottom:18px;margin-bottom:24px">
      <div style="display:flex;align-items:center;justify-content:center;gap:10px;margin-bottom:10px">
        <div style="width:38px;height:38px;background:#1a3c6e;border-radius:8px;
          display:flex;align-items:center;justify-content:center;color:#fff;
          font-weight:900;font-size:15px">TT</div>
        <div style="font-size:15px;font-weight:800;color:#1a3c6e">Thiru Technologies Pvt. Ltd.</div>
      </div>
      <div style="font-size:17px;font-weight:800;color:#1a3c6e;text-transform:uppercase;letter-spacing:1px">
        Master Service Agreement
      </div>
      <div style="font-size:12px;color:#64748b;margin-top:4px">
        Contract Ref: {env_id} &nbsp;·&nbsp; April 6, 2026
      </div>
    </div>

    <div class="ct2">1. Parties</div>
    <div class="party-g">
      <div class="party-b"><b>Service Provider</b>
        Thiru Technologies Pvt. Ltd.<br>123 Tech Park, Chennai<br>
        Tamil Nadu 600001, India<br>revops@thirutech.com
      </div>
      <div class="party-b"><b>Client</b>
        {signer_name}<br>456 Enterprise Way<br>
        Mumbai, MH 400001<br>procurement@acmecorp.com
      </div>
    </div>

    <div class="ct2">2. Scope of Services</div>
    <table class="ctbl">
      <thead><tr><th>#</th><th>Description</th><th>Amount (USD)</th></tr></thead>
      <tbody>
        <tr><td>1</td><td>Cloud Infrastructure Setup</td><td>8,000</td></tr>
        <tr><td>2</td><td>24×7 Managed Support — 6 mo</td><td>6,000</td></tr>
        <tr><td>3</td><td>Security Audit &amp; Hardening</td><td>2,500</td></tr>
        <tr><td>4</td><td>DevOps Pipeline Setup</td><td>2,000</td></tr>
        <tr class="tr"><td colspan="2"><b>TOTAL</b></td><td><b>USD 18,500</b></td></tr>
      </tbody>
    </table>

    <div class="ct2">3. Key Terms</div>
    <div style="font-size:12px;line-height:1.85;color:#374151">
      <b>Payment:</b> Net 30 days from invoice.&nbsp;
      <b>Delivery:</b> Within 5 business days of execution.&nbsp;
      <b>Governing Law:</b> Laws of India, Chennai jurisdiction.&nbsp;
      <b>Termination:</b> 30 days written notice.&nbsp;
      <b>Liability:</b> Capped at USD 18,500.&nbsp;
      <b>Validity:</b> Until April 30, 2026.
    </div>

    <div class="ct2">4. AI Analysis</div>
    <div class="ai-box">
      <b>🤖 OpenAI GPT-4o Contract Review</b><br>
      <div style="display:flex;gap:12px;flex-wrap:wrap;margin:8px 0">
        <span>Risk: <b style="background:#dcfce7;color:#166534;padding:1px 8px;border-radius:10px">LOW</b></span>
        <span>Action: <b style="color:#1d4ed8">APPROVE</b></span>
        <span>Tax: <b style="color:#166534">PASS ✓</b></span>
      </div>
      <div style="font-size:11px;color:#92400e;font-style:italic">
        Quote Q-99821 for {signer_name} — USD 18,500 — low risk, valid tax, approved.
      </div>
    </div>

    <div class="ct2">5. Signatures</div>
    <div class="sig-grid">
      <div>
        <div class="sig-label"><b>CLIENT SIGNATURE</b><br>{signer_name}</div>
        <div class="{sig_class}" id="sigBox" onclick="addSig()">
          <span id="sigPh">{sig_placeholder}</span>
          <span id="sigTxt" style="{'display:block' if signed else 'display:none'}">{sig_text}</span>
        </div>
        <div style="font-size:10px;color:#94a3b8;margin-top:5px">Date: April 6, 2026</div>
      </div>
      <div>
        <div class="sig-label"><b>SERVICE PROVIDER</b><br>Thiru Technologies Pvt. Ltd.</div>
        <div class="sig-provider">T. Murugan</div>
        <div style="font-size:10px;color:#22c55e;margin-top:5px">✅ Counter-signed Apr 1, 2026</div>
      </div>
    </div>

    <div style="text-align:center;font-size:10px;color:#94a3b8;
      margin-top:36px;padding-top:16px;border-top:1px solid #f1f5f9">
      Legally binding electronic signature · Envelope {env_id} · Thiru Technologies © 2026
    </div>
  </div>

  <!-- Sidebar -->
  <div class="side-pane">
    <div style="margin-bottom:18px">
      <div style="font-size:13px;font-weight:700;color:#374151;margin-bottom:10px">📋 Envelope</div>
      <div style="font-size:12px;line-height:2">
        <div style="display:flex;justify-content:space-between">
          <span style="color:#64748b">Envelope ID</span>
          <code style="color:#7c3aed;font-size:10px">{env_id[:14]}…</code>
        </div>
        <div style="display:flex;justify-content:space-between">
          <span style="color:#64748b">Signer</span><span style="font-weight:500">{signer_name}</span>
        </div>
        <div style="display:flex;justify-content:space-between">
          <span style="color:#64748b">Status</span>
          <span class="badge {'b-completed' if signed else 'b-pending'}" id="statusBadge">
            {'completed' if signed else 'pending'}
          </span>
        </div>
        <div style="display:flex;justify-content:space-between">
          <span style="color:#64748b">Expires</span><span>Apr 30, 2026</span>
        </div>
      </div>
    </div>

    <div class="divider"></div>
    <div style="font-size:13px;font-weight:700;color:#374151;margin-bottom:10px">✅ Checklist</div>
    <div id="checklist">
      <div class="chk-item"><div class="chk-dot cd">✓</div> Document opened</div>
      <div class="chk-item"><div class="chk-dot cd">✓</div> Identity verified</div>
      <div class="chk-item">
        <div class="chk-dot {'cd' if signed else 'ca'}" id="c3">{'✓' if signed else '3'}</div>
        <span id="c3t">{'Signature applied' if signed else 'Apply signature'}</span>
      </div>
      <div class="chk-item">
        <div class="chk-dot ci" id="c4">4</div><span id="c4t">Accept &amp; consent</span>
      </div>
      <div class="chk-item"><div class="chk-dot ci" id="c5">5</div> Submit</div>
    </div>

    <div class="divider"></div>
    <div style="background:#fff;border:1.5px solid #e2e8f0;border-radius:8px;padding:12px">
      <label style="display:flex;gap:9px;align-items:flex-start;font-size:12px;
        color:#374151;cursor:pointer;line-height:1.6">
        <input type="checkbox" id="consent" onchange="chk()" style="margin-top:2px;width:15px;height:15px;flex-shrink:0">
        I have read and understood this agreement and I consent to sign electronically. This is a legally binding signature.
      </label>
    </div>

    <button class="sign-btn" id="signBtn" onclick="doSign()" {'disabled' if not signed else ''}>
      {'✅ Already Signed' if signed else '✍️ Sign &amp; Complete'}
    </button>
    <button class="decline-btn" onclick="decline()">Decline to Sign</button>

    <div style="margin-top:14px;font-size:11px;color:#94a3b8;text-align:center;line-height:1.6">
      🔒 Encrypted &amp; Verified<br>Copy sent to {signer_email}
    </div>
  </div>
</div>

<!-- Success Modal -->
<div class="modal" id="modal">
  <div class="modal-box">
    <div style="font-size:66px;margin-bottom:14px">🎉</div>
    <div style="font-size:22px;font-weight:800;color:#166534;margin-bottom:8px">Document Signed!</div>
    <div style="font-size:13px;color:#64748b;margin-bottom:6px">
      Master Service Agreement signed successfully.
    </div>
    <div style="font-size:12px;color:#94a3b8;margin-bottom:22px">
      ID: <code>{env_id}</code><br>Copy sent to <b>{signer_email}</b>
    </div>
    <div style="display:flex;flex-direction:column;gap:9px">
      <button onclick="finish()" style="padding:12px;background:linear-gradient(135deg,#15803d,#22c55e);
        color:#fff;border:none;border-radius:9px;font-size:14px;font-weight:700;cursor:pointer">
        ✅ Continue
      </button>
      <a href="/portal" style="padding:10px;background:#f1f5f9;border-radius:9px;
        font-size:13px;font-weight:600;color:#475569;text-decoration:none;text-align:center;display:block">
        Dashboard
      </a>
    </div>
  </div>
</div>

<script>
const ENV="{env_id}", RET="{return_url}";
let isSigned={'true' if signed else 'false'};

function addSig(){{
  if(isSigned) return;
  const b=document.getElementById('sigBox');
  b.className='sig-done'; b.onclick=null;
  document.getElementById('sigPh').style.display='none';
  document.getElementById('sigTxt').style.display='block';
  document.getElementById('sigTxt').textContent="{signer_name}";
  document.getElementById('c3').className='chk-dot cd';
  document.getElementById('c3').textContent='✓';
  document.getElementById('c3t').textContent='Signature applied ✓';
  isSigned=true; chk();
}}

function chk(){{
  const ok=document.getElementById('consent').checked;
  document.getElementById('signBtn').disabled=!(isSigned&&ok);
  if(ok){{
    document.getElementById('c4').className='chk-dot cd';
    document.getElementById('c4').textContent='✓';
    document.getElementById('c4t').textContent='Consent given ✓';
  }}
}}

async function doSign(){{
  const btn=document.getElementById('signBtn');
  btn.disabled=true; btn.innerHTML='<span class="spin"></span> Processing…';
  document.getElementById('c5').className='chk-dot ca';
  try{{
    await fetch('/docusign/sign/'+ENV+'/complete',{{
      method:'POST',headers:{{'Content-Type':'application/json'}},
      body:JSON.stringify({{signedBy:"{signer_name}",email:"{signer_email}"}})
    }});
  }}catch(e){{}}
  setTimeout(()=>{{
    document.getElementById('c5').className='chk-dot cd';
    document.getElementById('c5').textContent='✓';
    document.getElementById('statusBadge').className='badge b-completed';
    document.getElementById('statusBadge').textContent='completed';
    document.getElementById('modal').classList.add('show');
  }},1000);
}}

function finish(){{
  const u=RET||'/portal';
  window.location.href=u+(u.includes('?')?'&':'?')+'event=signing_complete&envelopeId='+ENV;
}}
function decline(){{
  if(confirm('Decline signing? This will be recorded.'))
    window.location.href=(RET||'/portal')+'?event=decline&envelopeId='+ENV;
}}
</script>
"""

# ─────────────────────────────────────────────
#  PAGE: SIGNED DONE
# ─────────────────────────────────────────────
def render_done(env_id):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    return CSS + f"""
<style>
body{{display:flex;align-items:center;justify-content:center;
  min-height:100vh;background:#f0fdf4}}
</style>
<div style="background:#fff;border-radius:18px;padding:52px 44px;max-width:500px;
  text-align:center;box-shadow:0 8px 40px rgba(0,0,0,.1)">
  <div style="width:76px;height:76px;background:#dcfce7;border-radius:50%;
    display:flex;align-items:center;justify-content:center;font-size:38px;margin:0 auto 18px">✅</div>
  <div style="font-size:24px;font-weight:800;color:#166534;margin-bottom:8px">Signing Complete!</div>
  <div style="font-size:14px;color:#374151;margin-bottom:6px">
    The document has been <b>successfully signed</b>.<br>All parties have been notified.
  </div>
  <div style="background:#f8fafc;border-radius:10px;padding:14px;margin:20px 0;font-size:12px;text-align:left">
    <div style="display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid #f1f5f9">
      <span style="color:#64748b">Envelope ID</span>
      <code style="color:#7c3aed">{env_id}</code>
    </div>
    <div style="display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid #f1f5f9">
      <span style="color:#64748b">Event</span>
      <span style="color:#166534;font-weight:600">signing_complete</span>
    </div>
    <div style="display:flex;justify-content:space-between;padding:5px 0">
      <span style="color:#64748b">Timestamp</span><span>{ts}</span>
    </div>
  </div>
  <div style="display:flex;flex-direction:column;gap:9px">
    <a href="/portal" class="btn bp" style="justify-content:center">🏠 Dashboard</a>
    <a href="/portal/envelopes" class="btn bg" style="justify-content:center">📋 All Envelopes</a>
  </div>
</div>
"""

# ─────────────────────────────────────────────
#  PAGE: ACTIVITY LOG
# ─────────────────────────────────────────────
def render_activity():
    rows = "".join(f"""<tr>
      <td style="font-size:11px;color:#64748b">{a['timestamp']}</td>
      <td><span style="background:#dbeafe;color:#1d4ed8;padding:2px 8px;border-radius:4px;
        font-size:11px;font-family:monospace">{a['action']}</span></td>
      <td><code style="font-size:11px;color:#7c3aed">{a.get('envelopeId','—')}</code></td>
      <td style="font-size:12px;color:#64748b">{a.get('detail','')}</td>
    </tr>""" for a in reversed(activity_log)) or '<tr><td colspan="4" class="etd">No activity yet.</td></tr>'
    return CSS + navbar("activity") + f"""
<div class="wrap">
  <div class="pt" style="margin-bottom:20px">📜 Audit Log</div>
  <div class="card">
    <table>
      <thead><tr><th>Timestamp</th><th>Action</th><th>Envelope ID</th><th>Detail</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
</div>
"""

# ═══════════════════════════════════════════════════════
#  FLASK ROUTES
# ═══════════════════════════════════════════════════════

@app.route("/")
def root():
    return redirect("/portal")

@app.route("/login", methods=["GET"])
def login_get():
    return render_login(False)

@app.route("/login", methods=["POST"])
def login_post():
    em = request.form.get("email","").strip()
    pw = request.form.get("password","").strip()
    if em == DEMO_USER["email"] and pw == DEMO_USER["password"]:
        session["user"] = DEMO_USER
        return redirect("/portal")
    return render_login(True)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/portal")
def dashboard():
    return render_dashboard()

@app.route("/portal/send")
def send():
    return render_send()

@app.route("/portal/envelopes")
def all_envelopes():
    return render_envelopes()

@app.route("/portal/envelope/<env_id>")
def envelope_detail(env_id):
    return render_envelope_detail(env_id)

@app.route("/portal/sign-demo")
def sign_demo():
    # Pick the latest unsigned envelope or create a demo URL
    for env in reversed(list(envelopes.values())):
        if env["status"] == "sent":
            sig = env.get("recipients",{}).get("signers",[{}])[0]
            return redirect(f"/docusign/sign?envelopeId={env['envelopeId']}&name={sig.get('name','Signer')}&email={sig.get('email','demo@example.com')}")
    return redirect("/portal/send")

@app.route("/portal/reports")
def reports():
    return redirect("/portal")

@app.route("/portal/activity")
def activity():
    return render_activity()

# ── DocuSign Signing Pages ──────────────────────────────────────
@app.route("/docusign/sign")
def sign_page():
    env_id  = request.args.get("envelopeId", "ENV-DEMO-001")
    name    = request.args.get("name",  "Ramesh Kumar")
    email   = request.args.get("email", "procurement@acmecorp.com")
    ret_url = request.args.get("returnUrl", "/docusign/sign/done")
    return render_sign_page(env_id, name, email, ret_url)

@app.route("/docusign/sign/<envelope_id>/complete", methods=["POST"])
def sign_complete(envelope_id):
    body = request.get_json(force=True) or {}
    env  = envelopes.get(envelope_id)
    if env:
        env["status"] = "completed"
        env["completedDateTime"] = now_iso()
        for s in env.get("recipients",{}).get("signers",[]):
            s["status"]        = "completed"
            s["signedDateTime"] = now_iso()
    log_action("envelope_signed", envelope_id, f"Signed by {body.get('signedBy','?')}")
    return jsonify({"envelopeId": envelope_id, "status": "completed", "signedAt": now_iso()})

@app.route("/docusign/sign/done")
def sign_done():
    env_id = request.args.get("envelopeId","")
    return render_done(env_id)

# ── DocuSign REST API ───────────────────────────────────────────
@app.route("/docusign/accounts/<account_id>/envelopes", methods=["POST"])
def create_envelope(account_id):
    body   = request.get_json(force=True) or {}
    env_id = "ENV-" + str(uuid.uuid4()).upper()[:12]
    signer = body.get("recipients",{}).get("signers",[{}])[0]
    env = {
        "envelopeId": env_id, "accountId": account_id, "status": "sent",
        "subject":    body.get("emailSubject","Untitled"),
        "createdDateTime":      now_iso(),
        "lastModifiedDateTime": now_iso(),
        "completedDateTime":    None,
        "documents":  body.get("documents",[]),
        "recipients": {"signers":[{
            "recipientId":  signer.get("recipientId","1"),
            "name":         signer.get("name","Signer"),
            "email":        signer.get("email","signer@example.com"),
            "routingOrder": signer.get("routingOrder","1"),
            "status":       "sent",
            "sentDateTime": now_iso(),
            "signedDateTime": None,
        }]},
        "envelopeUri": f"/docusign/accounts/{account_id}/envelopes/{env_id}",
    }
    envelopes[env_id] = env
    log_action("envelope_created", env_id, signer.get("email","?"))
    return jsonify({"envelopeId": env_id, "status": "sent", "uri": env["envelopeUri"]}), 201

@app.route("/docusign/accounts/<account_id>/envelopes/<envelope_id>", methods=["GET"])
def get_envelope(account_id, envelope_id):
    env = envelopes.get(envelope_id) or {
        "envelopeId": envelope_id, "status": "completed",
        "accountId": account_id, "subject": "Demo Envelope",
        "createdDateTime": now_iso(), "completedDateTime": now_iso(),
        "documents": [{"documentId":"1","name":"Demo_Contract.pdf"}],
        "recipients": {"signers":[{"recipientId":"1","name":"Demo Signer",
            "email":"demo@example.com","routingOrder":"1",
            "status":"completed","sentDateTime":now_iso(),"signedDateTime":now_iso()}]},
    }
    return jsonify(env)

@app.route("/docusign/accounts/<account_id>/envelopes/<envelope_id>", methods=["PUT"])
def update_envelope(account_id, envelope_id):
    env  = envelopes.get(envelope_id)
    body = request.get_json(force=True) or {}
    if env and body.get("status") == "voided":
        env["status"] = "voided"
        env["voidedDateTime"] = now_iso()
        env["voidedReason"]   = body.get("voidedReason","Voided")
        log_action("envelope_voided", envelope_id)
    return jsonify({"envelopeId": envelope_id, "status": env["status"] if env else "unknown"})

@app.route("/docusign/accounts/<account_id>/envelopes", methods=["GET"])
def list_envelopes(account_id):
    envs = list(envelopes.values())
    return jsonify({"resultSetSize": len(envs), "totalSetSize": len(envs), "envelopes": envs})

@app.route("/docusign/accounts/<account_id>/envelopes/<envelope_id>/recipients", methods=["GET"])
def get_recipients(account_id, envelope_id):
    env = envelopes.get(envelope_id, {"recipients":{"signers":[]}})
    return jsonify(env["recipients"])

@app.route("/docusign/accounts/<account_id>/envelopes/<envelope_id>/views/recipient", methods=["POST"])
def get_signing_url(account_id, envelope_id):
    body = request.get_json(force=True) or {}
    url  = (f"http://localhost:5000/docusign/sign?envelopeId={envelope_id}"
            f"&name={body.get('userName','Signer')}"
            f"&email={body.get('email','signer@example.com')}"
            f"&returnUrl={body.get('returnUrl','/docusign/sign/done')}")
    log_action("signing_url_created", envelope_id, body.get("email","?"))
    return jsonify({"url": url})

@app.route("/docusign/accounts/<account_id>/envelopes/<envelope_id>/documents/combined", methods=["GET"])
def get_document(account_id, envelope_id):
    env    = envelopes.get(envelope_id, {})
    signer = env.get("recipients",{}).get("signers",[{}])[0] if env else {}
    content = (f"%PDF-1.4 Signed Contract\nEnvelope:{envelope_id}\n"
               f"Signer:{signer.get('name','?')}<{signer.get('email','?')}>\n"
               f"Completed:{env.get('completedDateTime','pending')}").encode()
    log_action("document_downloaded", envelope_id)
    return jsonify({
        "documentBase64": base64.b64encode(content).decode(),
        "fileName":       f"SignedContract_{envelope_id}.pdf",
        "mimeType":       "application/pdf",
        "envelopeId":     envelope_id,
        "status":         env.get("status","completed"),
    })

@app.route("/docusign/activity")
def get_activity():
    return jsonify({"count": len(activity_log), "activity": list(reversed(activity_log))})

# ── Legacy root JSON for bot health checks ──
@app.route("/docusign", methods=["GET"])
def docusign_base():
    return jsonify({"status": "✅ Mock DocuSign Active", "portal": "http://localhost:5000/portal"})

# ═══════════════════════════════════════════════════════
if __name__ == "__main__":
    print("\n🚀  DocuSign Mock POC — Realistic UI")
    print("    ➜  http://localhost:5000")
    print("    Email:    revops@thirutech.com")
    print("    Password: Demo@1234\n")
    app.run(port=5000, debug=True)