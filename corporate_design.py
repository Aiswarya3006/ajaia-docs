from pathlib import Path
from datetime import datetime
import shutil

templates = Path("templates")

if not templates.exists():
    raise SystemExit("templates folder not found")

backup = Path("design_backup_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
shutil.copytree(templates, backup)

css = r"""
/* AJAIA CORPORATE DESIGN */
:root {
  --brand:#087e83;
  --brand-dark:#075b62;
  --navy:#14283f;
  --ink:#1c2d40;
  --muted:#758496;
  --paper:#ffffff;
  --line:#e5ebed;
  --soft:#f2f7f6;
  --shadow:0 14px 40px rgba(20,40,63,.075);
}

* {box-sizing:border-box;}

body {
  font-family:Inter,"Segoe UI",Arial,sans-serif !important;
  color:var(--ink) !important;
  background:
    radial-gradient(ellipse at 8% 8%,rgba(8,126,131,.12),transparent 32%),
    radial-gradient(ellipse at 92% 88%,rgba(20,40,63,.08),transparent 34%),
    linear-gradient(135deg,#f5f8f7,#edf3f5) !important;
  min-height:100vh;
  line-height:1.65;
}

body:before {
  content:"";
  position:fixed;
  inset:0;
  pointer-events:none;
  z-index:-1;
  background-image:radial-gradient(rgba(20,40,63,.07) .7px,transparent .7px);
  background-size:22px 22px;
  opacity:.35;
}

h1,h2,h3,h4 {
  color:var(--navy) !important;
  font-family:Inter,"Segoe UI",sans-serif !important;
  letter-spacing:-.7px;
  font-weight:750 !important;
}

h1 {font-size:clamp(29px,4vw,42px) !important;}
h2 {font-size:25px !important;}

p {color:var(--muted);}

a {
  color:var(--brand);
  text-decoration:none;
  transition:all .2s ease;
}

a:hover {color:var(--brand-dark);}

header,nav {
  background:rgba(255,255,255,.88);
  backdrop-filter:blur(18px);
}

button,input[type=submit],.btn {
  border-radius:11px !important;
  font-weight:700 !important;
  transition:all .22s ease !important;
}

button[type=submit],input[type=submit],.btn-primary {
  background:linear-gradient(135deg,#0b9292,#086b75) !important;
  color:#fff !important;
  box-shadow:0 6px 16px rgba(8,126,131,.2);
}

button:hover,input[type=submit]:hover,.btn:hover {
  transform:translateY(-2px);
  box-shadow:0 10px 22px rgba(8,126,131,.2);
}

input:not([type=checkbox]):not([type=radio]),
textarea,select {
  border:1px solid #dce5e7 !important;
  border-radius:11px !important;
  background:#fff !important;
  padding:12px 14px !important;
  color:var(--ink) !important;
  font:inherit !important;
  transition:.2s;
}

input:focus,textarea:focus,select:focus {
  outline:none !important;
  border-color:var(--brand) !important;
  box-shadow:0 0 0 4px rgba(8,126,131,.10) !important;
}

label {font-weight:650;color:#405467;}

.card,.panel,.document-card,.doc-card,.form-card,.auth-card,
[class*="card"],[class*="panel"] {
  background:rgba(255,255,255,.96);
  border:1px solid rgba(224,234,234,.95);
  border-radius:17px;
  box-shadow:var(--shadow);
}

table {
  border-collapse:collapse;
  width:100%;
  background:white;
  border-radius:13px;
  overflow:hidden;
}

th {
  background:#edf5f4;
  color:#45616a;
  text-align:left;
  font-size:12px;
  letter-spacing:.5px;
  text-transform:uppercase;
}

th,td {padding:13px 15px;border-bottom:1px solid var(--line);}
tr:hover td {background:#f6fbfa;}

.ql-toolbar.ql-snow {
  border:1px solid var(--line) !important;
  border-radius:12px 12px 0 0 !important;
  background:#f6faf9;
}

.ql-container.ql-snow {
  border:1px solid var(--line) !important;
  border-radius:0 0 12px 12px !important;
  background:white;
}

.ql-editor {
  min-height:350px;
  padding:26px !important;
  font-size:16px;
  line-height:1.8;
}

.messages,.message,.alert {
  border-radius:11px;
  padding:13px 16px;
  background:#eaf7f2;
  color:#176c54;
  border:1px solid #cfeade;
}

hr {border:0;border-top:1px solid var(--line);}

::selection {background:#c9e9e5;color:#123b42;}

@media(max-width:700px) {
  body {padding-left:12px;padding-right:12px;}
  h1 {font-size:29px !important;}
  th,td {padding:9px;font-size:13px;}
  .ql-editor {padding:15px !important;min-height:250px;}
}
"""

updated = 0

for page in templates.rglob("*.html"):
    content = page.read_text(encoding="utf-8")

    if "AJAIA_CORPORATE_DESIGN_2026" in content:
        continue

    style = (
        "\n<!-- AJAIA_CORPORATE_DESIGN_2026 -->\n"
        "<style>\n" + css + "\n</style>\n"
    )

    lower = content.lower()
    if "</head>" in lower:
        pos = lower.rfind("</head>")
        content = content[:pos] + style + content[pos:]
    else:
        content = style + content

    page.write_text(content, encoding="utf-8")
    updated += 1

print("Corporate design applied:", updated, "templates")
print("Backup created:", backup)
print("No Python, database or URL files changed.")
