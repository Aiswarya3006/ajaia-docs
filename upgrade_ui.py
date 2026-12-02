from pathlib import Path
from datetime import datetime
import shutil

root = Path.cwd()
templates = root / "templates"

if not templates.exists():
    raise SystemExit("ERROR: templates folder missing. Check project location.")

# Backup existing templates
backup = root / ("template_backup_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
shutil.copytree(templates, backup)

css = r"""
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
 --primary:#635bff;
 --primary2:#817aff;
 --dark:#171c32;
 --muted:#788198;
 --bg:#f5f6fc;
 --white:#fff;
 --border:#e9ebf3;
 --shadow:0 12px 35px rgba(30,35,80,.075);
 --radius:18px;
}

* {box-sizing:border-box;}

html {scroll-behavior:smooth;}

body {
 margin:0;
 min-height:100vh;
 color:var(--dark);
 font-family:'DM Sans',sans-serif;
 background:
  radial-gradient(ellipse at 8% 5%,rgba(99,91,255,.13),transparent 32%),
  radial-gradient(ellipse at 95% 95%,rgba(31,190,174,.09),transparent 30%),
  var(--bg);
 line-height:1.65;
}

h1,h2,h3,h4 {
 font-family:'Manrope',sans-serif;
 color:var(--dark);
 letter-spacing:-.6px;
 line-height:1.25;
}

h1 {font-size:clamp(28px,4vw,40px);font-weight:800;}
h2 {font-size:26px;font-weight:800;}
h3 {font-size:19px;font-weight:700;}

p {color:var(--muted);}
a {color:var(--primary);text-decoration:none;transition:.2s;}
a:hover {color:#4438d4;}

button,input[type=submit],.btn {
 border:0;
 border-radius:12px;
 padding:12px 20px;
 font-family:inherit;
 font-size:14px;
 font-weight:700;
 cursor:pointer;
 transition:.2s ease;
}

button[type=submit],input[type=submit],.btn-primary {
 color:white;
 background:linear-gradient(135deg,#766dff,#5146e5);
 box-shadow:0 5px 14px rgba(99,91,255,.18);
}

button:hover,input[type=submit]:hover,.btn:hover {
 transform:translateY(-2px);
 box-shadow:0 10px 22px rgba(99,91,255,.2);
}

input:not([type=checkbox]):not([type=radio]),
textarea,select {
 width:100%;
 padding:13px 15px;
 border:1px solid #e0e4ef;
 border-radius:12px;
 background:white;
 color:var(--dark);
 font:inherit;
 outline:none;
 transition:.2s;
}

input:focus,textarea:focus,select:focus {
 border-color:var(--primary);
 box-shadow:0 0 0 4px rgba(99,91,255,.1);
}

label {display:block;margin:10px 0 6px;font-weight:700;color:#434b60;}

.card,.panel,.document-card,.doc-card,.form-card,.auth-card,
[class*="card"],[class*="panel"] {
 border:1px solid var(--border);
 border-radius:var(--radius);
 background:rgba(255,255,255,.95);
 box-shadow:var(--shadow);
}

.document-card,.doc-card {transition:.2s;}
.document-card:hover,.doc-card:hover {transform:translateY(-3px);box-shadow:0 18px 40px rgba(30,35,80,.12);}

table {
 width:100%;
 border-collapse:collapse;
 background:white;
 border-radius:14px;
 overflow:hidden;
}

th {
 background:#f4f5fb;
 color:#626b81;
 font-size:12px;
 text-transform:uppercase;
 letter-spacing:.5px;
 text-align:left;
}

th,td {padding:14px 16px;border-bottom:1px solid var(--border);}
tr:hover td {background:#fafaff;}

.ql-toolbar.ql-snow {
 border:1px solid var(--border)!important;
 border-radius:14px 14px 0 0!important;
 background:#fafaff;
}

.ql-container.ql-snow {
 border:1px solid var(--border)!important;
 border-radius:0 0 14px 14px!important;
 background:white;
 font-family:'DM Sans',sans-serif!important;
}

.ql-editor {min-height:350px;font-size:16px;line-height:1.8;padding:28px!important;}

.messages,.message,.alert {
 padding:13px 16px;
 border-radius:12px;
 background:#eafaf2;
 color:#137a51;
 border:1px solid #d1f0df;
 margin:14px 0;
}

hr {border:0;border-top:1px solid var(--border);margin:24px 0;}
small {color:var(--muted);}
img {max-width:100%;}

::selection {background:#dedbff;color:#30266f;}

@media(max-width:700px) {
 body {padding-left:12px;padding-right:12px;}
 h1 {font-size:29px;}
 h2 {font-size:23px;}
 th,td {padding:10px;font-size:13px;}
 .ql-editor {min-height:250px;padding:16px!important;}
 button,input[type=submit] {max-width:100%;}
}
"""

updated = 0

for page in templates.rglob("*.html"):
    content = page.read_text(encoding="utf-8")

    if "AJAIA_PREMIUM_DESIGN_V2" in content:
        continue

    style = (
        "\n<!-- AJAIA_PREMIUM_DESIGN_V2 -->\n"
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

print("======================================")
print("AJAIA DOCS UI UPGRADE COMPLETED")
print("Templates updated:", updated)
print("Backup folder:", backup.name)
print("======================================")
