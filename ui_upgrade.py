
cd C:\Users\AISWARYA\OneDrive\Documents\Desktop\ajaia-docs
.\venv\Scripts\Activate.ps1

@'
from pathlib import Path

templates = Path("templates")
if not templates.exists():
    raise SystemExit("ERROR: templates folder not found. Check project folder.")

css = r"""
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
  --primary:#635bff;
  --primary-dark:#5046e5;
  --ink:#172033;
  --muted:#778198;
  --surface:#ffffff;
  --line:#e9ecf4;
  --bg:#f5f6fc;
  --radius:20px;
  --shadow:0 12px 40px rgba(34,42,80,.08);
}
* { box-sizing:border-box; }
html { scroll-behavior:smooth; }
body {
  margin:0!important;
  min-height:100vh;
  font-family:'DM Sans','Manrope',sans-serif!important;
  color:var(--ink)!important;
  background:
    radial-gradient(ellipse at 10% 0%,rgba(99,91,255,.12),transparent 35%),
    radial-gradient(ellipse at 95% 90%,rgba(32,190,180,.09),transparent 30%),
    var(--bg)!important;
  line-height:1.6;
}
h1,h2,h3,h4 {font-family:'Manrope',sans-serif!important;letter-spacing:-.7px;color:var(--ink);}
h1 {font-size:clamp(28px,4vw,42px)!important;font-weight:800!important;}
h2 {font-weight:800!important;}
p {color:var(--muted);}
a {color:var(--primary);text-decoration:none;transition:.2s;}
a:hover {color:var(--primary-dark);}
button,.btn,input[type=submit],a.button {
  border:0!important;border-radius:12px!important;
  padding:12px 20px!important;
  font-family:inherit!important;font-weight:700!important;
  cursor:pointer;transition:transform .2s,box-shadow .2s,background .2s;
}
button:hover,.btn:hover,input[type=submit]:hover {
  transform:translateY(-2px);
  box-shadow:0 9px 22px rgba(99,91,255,.22);
}
button[type=submit],input[type=submit],.btn-primary {
  background:linear-gradient(135deg,#7168ff,#5046e5)!important;
  color:white!important;
}
input:not([type=checkbox]):not([type=radio]),textarea,select {
  width:100%;padding:13px 15px!important;
  border:1px solid #e2e5ef!important;border-radius:12px!important;
  background:#fff!important;color:var(--ink)!important;
  font:inherit!important;outline:none;transition:.2s;
}
input:focus,textarea:focus,select:focus {
  border-color:#817aff!important;
  box-shadow:0 0 0 4px rgba(99,91,255,.11)!important;
}
label {font-weight:700;color:#414b61;display:block;margin:10px 0 6px;}
form {max-width:100%;}
.card,.document-card,.doc-card,.panel,.form-card,.editor-card,.auth-card,
[class*="card"],[class*="panel"] {
  border:1px solid rgba(230,233,244,.9);
  border-radius:var(--radius);
  background:rgba(255,255,255,.92);
  box-shadow:var(--shadow);
  transition:transform .22s,box-shadow .22s;
}
.document-card:hover,.doc-card:hover,[class*="card"]:hover {
  box-shadow:0 18px 45px rgba(34,42,80,.12);
}
table {width:100%;border-collapse:collapse;background:white;border-radius:14px;overflow:hidden;}
th {background:#f5f6fc;color:#59627a;text-align:left;font-size:13px;text-transform:uppercase;letter-spacing:.5px;}
th,td {padding:14px 16px;border-bottom:1px solid var(--line);}
tr:hover td {background:#fafaff;}
nav,header {backdrop-filter:blur(18px);}
hr {border:0;border-top:1px solid var(--line);margin:24px 0;}
.messages,.message,.alert {
  padding:13px 16px;border-radius:12px;background:#eefbf5;
  color:#147b54;border:1px solid #d2f2e3;margin:14px 0;
}
.ql-toolbar.ql-snow {border:1px solid var(--line)!important;border-radius:14px 14px 0 0!important;background:#fafaff;}
.ql-container.ql-snow {border:1px solid var(--line)!important;border-radius:0 0 14px 14px!important;background:white;font-family:inherit!important;}
.ql-editor {min-height:300px;font-size:16px;line-height:1.8;}
small,.muted {color:var(--muted);}
img {max-width:100%;}
.container,.dashboard,.workspace,.main-content {max-width:1200px;margin-left:auto;margin-right:auto;}
::selection {background:#dcd9ff;color:#29216f;}
@media(max-width:700px) {
  body {padding-left:12px!important;padding-right:12px!important;}
  h1 {font-size:29px!important;}
  .card,[class*="card"] {border-radius:16px;}
  table {display:block;overflow-x:auto;}
  button,.btn,input[type=submit] {max-width:100%;}
}
"""

count = 0
for page in templates.rglob("*.html"):
    content = page.read_text(encoding="utf-8")
    if "AJAIA_PREMIUM_UI" in content:
        continue
    style = "\n<!-- AJAIA_PREMIUM_UI -->\n<style>\n" + css + "\n</style>\n"
    if "</head>" in content.lower():
        pos = content.lower().find("</head>")
        content = content[:pos] + style + content[pos:]
    else:
        content = style + content
    page.write_text(content, encoding="utf-8")
    count += 1

print(f"SUCCESS: Premium UI applied to {count} HTML templates.")
'@ | Set-Content -Encoding UTF8 .\upgrade_ui.py

python .\upgrade_ui.py
python manage.py check
