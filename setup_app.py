
from pathlib import Path
import re
import subprocess
import sys

BASE = Path(__file__).resolve().parent

files = {
    "documents/models.py": r"""
from django.db import models
from django.contrib.auth.models import User

class Document(models.Model):
    title = models.CharField(max_length=200, default="Untitled document")
    content = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="owned_documents")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class DocumentShare(models.Model):
    VIEWER = "viewer"
    EDITOR = "editor"
    ROLE_CHOICES = [(VIEWER, "Viewer"), (EDITOR, "Editor")]
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="shares")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="document_shares")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=VIEWER)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["document", "user"], name="unique_document_share")
        ]
""",
    "documents/views.py": r"""
import bleach
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST
from .models import Document, DocumentShare

ALLOWED_TAGS = [
    "p", "br", "strong", "b", "em", "i", "u",
    "h1", "h2", "h3", "ol", "ul", "li", "blockquote"
]

def access_role(doc, user):
    if doc.owner_id == user.id:
        return "editor"
    share = DocumentShare.objects.filter(document=doc, user=user).first()
    return share.role if share else None

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("dashboard")
    return render(request, "login.html", {"form": form})

@login_required
def dashboard(request):
    owned = Document.objects.filter(owner=request.user).order_by("-updated_at")
    shared = Document.objects.filter(shares__user=request.user).order_by("-updated_at")
    return render(request, "dashboard.html", {"owned": owned, "shared": shared})

@login_required
def create_document(request):
    doc = Document.objects.create(owner=request.user)
    return redirect("editor", pk=doc.pk)

@login_required
def editor(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    role = access_role(doc, request.user)
    if not role:
        return HttpResponseForbidden("You do not have access to this document.")
    can_edit = role == "editor"

    if request.method == "POST":
        if not can_edit:
            return HttpResponseForbidden("View-only access.")
        doc.title = request.POST.get("title", "Untitled document")[:200]
        raw = request.POST.get("content", "")
        doc.content = bleach.clean(raw, tags=ALLOWED_TAGS, attributes={}, strip=True)
        doc.save()
        messages.success(request, "Document saved.")
        return redirect("editor", pk=doc.pk)

    return render(request, "editor.html", {
        "doc": doc, "can_edit": can_edit, "is_owner": doc.owner_id == request.user.id
    })

@login_required
def upload_document(request):
    if request.method == "POST":
        uploaded = request.FILES.get("file")
        if not uploaded:
            messages.error(request, "Choose a file first.")
            return redirect("dashboard")
        if uploaded.size > 2 * 1024 * 1024:
            messages.error(request, "Maximum upload size is 2 MB.")
            return redirect("dashboard")
        if not uploaded.name.lower().endswith((".txt", ".md")):
            messages.error(request, "Only TXT and Markdown files are supported.")
            return redirect("dashboard")
        try:
            content = uploaded.read().decode("utf-8")
        except UnicodeDecodeError:
            messages.error(request, "File must use UTF-8 encoding.")
            return redirect("dashboard")
        doc = Document.objects.create(
            owner=request.user,
            title=uploaded.name[:200],
            content="<p>" + bleach.clean(content, tags=[], strip=True).replace("\n", "<br>") + "</p>"
        )
        return redirect("editor", pk=doc.pk)
    return redirect("dashboard")

@login_required
def sharing(request, pk):
    doc = get_object_or_404(Document, pk=pk, owner=request.user)
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        role = request.POST.get("role", "viewer")
        user = User.objects.filter(email__iexact=email).first()
        if not user:
            messages.error(request, "No registered user found with that email.")
        elif user == request.user:
            messages.error(request, "You are already the owner.")
        elif role not in ("viewer", "editor"):
            messages.error(request, "Invalid permission.")
        else:
            DocumentShare.objects.update_or_create(
                document=doc, user=user, defaults={"role": role}
            )
            messages.success(request, "Document access updated.")
    shares = doc.shares.select_related("user")
    return render(request, "sharing.html", {"doc": doc, "shares": shares})

@login_required
@require_POST
def delete_document(request, pk):
    doc = get_object_or_404(Document, pk=pk, owner=request.user)
    doc.delete()
    messages.success(request, "Document deleted.")
    return redirect("dashboard")

@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")
""",
    "documents/urls.py": r"""
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("create/", views.create_document, name="create_document"),
    path("document/<int:pk>/", views.editor, name="editor"),
    path("upload/", views.upload_document, name="upload_document"),
    path("share/<int:pk>/", views.sharing, name="sharing"),
    path("delete/<int:pk>/", views.delete_document, name="delete_document"),
]
""",
    "documents/tests.py": r"""
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Document, DocumentShare

class DocumentAccessTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="TestPass123!")
        self.other = User.objects.create_user(username="other", password="TestPass123!")
        self.doc = Document.objects.create(owner=self.owner, title="Private document")

    def test_owner_can_open_document(self):
        self.client.login(username="owner", password="TestPass123!")
        response = self.client.get(reverse("editor", args=[self.doc.pk]))
        self.assertEqual(response.status_code, 200)

    def test_unshared_user_is_forbidden(self):
        self.client.login(username="other", password="TestPass123!")
        response = self.client.get(reverse("editor", args=[self.doc.pk]))
        self.assertEqual(response.status_code, 403)

    def test_viewer_cannot_save(self):
        DocumentShare.objects.create(document=self.doc, user=self.other, role="viewer")
        self.client.login(username="other", password="TestPass123!")
        response = self.client.post(reverse("editor", args=[self.doc.pk]), {
            "title": "Changed", "content": "<p>Changed</p>"
        })
        self.assertEqual(response.status_code, 403)
""",
    "templates/login.html": r"""
<!DOCTYPE html>
<html><head><title>Ajaia Docs - Login</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;background:#f3f5fa;display:grid;place-items:center;min-height:90vh}
.card{background:white;padding:32px;border-radius:14px;width:min(360px,85%)}
input{padding:12px;width:90%;margin:8px 0;border:1px solid #ddd;border-radius:6px}
button{padding:12px 20px;background:#315efb;color:white;border:0;border-radius:6px}
</style></head><body><div class="card">
<h1>Ajaia Docs</h1><p>Sign in to your workspace</p>
<form method="post">{% csrf_token %}
{{ form.as_p }}<button type="submit">Login</button>
</form></div></body></html>
""",
    "templates/dashboard.html": r"""
<!DOCTYPE html><html><head><title>Ajaia Docs</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;background:#f4f6fa;margin:0;color:#202536}
header{background:white;padding:18px 5%;display:flex;justify-content:space-between;align-items:center}
main{max-width:950px;margin:35px auto;padding:0 18px}
.card{background:white;padding:20px;border-radius:12px;margin:14px 0}
button,.btn{padding:10px 16px;background:#315efb;color:white;border:0;border-radius:7px;text-decoration:none;cursor:pointer}
a{color:#315efb}input{padding:10px}
.item{padding:12px;border-bottom:1px solid #eee}
</style></head><body>
<header><strong>Ajaia Docs</strong>
<form method="post" action="/logout/">{% csrf_token %}<button>Logout</button></form></header>
<main>
{% for message in messages %}<p>{{ message }}</p>{% endfor %}
<h1>Your documents</h1>
<div class="card"><a class="btn" href="/create/">+ Create document</a>
<h3>Import a TXT or Markdown file</h3>
<form method="post" action="/upload/" enctype="multipart/form-data">
{% csrf_token %}<input type="file" name="file" accept=".txt,.md" required>
<button type="submit">Upload</button></form></div>
<div class="card"><h2>Owned by you</h2>
{% for doc in owned %}<div class="item">
<a href="/document/{{ doc.pk }}/">{{ doc.title }}</a>
<small> · Updated {{ doc.updated_at }}</small>
<form method="post" action="/delete/{{ doc.pk }}/" style="display:inline">
{% csrf_token %}<button onclick="return confirm('Delete this document?')">Delete</button></form>
</div>{% empty %}<p>No documents yet. Create your first document.</p>{% endfor %}
</div>
<div class="card"><h2>Shared with you</h2>
{% for doc in shared %}<div class="item"><a href="/document/{{ doc.pk }}/">{{ doc.title }}</a>
<small> · Owner: {{ doc.owner.username }}</small></div>
{% empty %}<p>No shared documents.</p>{% endfor %}</div>
</main></body></html>
""",
    "templates/editor.html": r"""
<!DOCTYPE html><html><head><title>{{ doc.title }}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://cdn.jsdelivr.net/npm/quill@1.3.7/dist/quill.snow.css" rel="stylesheet">
<style>
body{font-family:Arial;margin:0;background:#f4f6fa}
header{background:white;padding:14px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
header input{padding:10px;border:1px solid #ddd;border-radius:6px;flex:1;min-width:160px}
button{padding:10px 16px;background:#315efb;color:white;border:0;border-radius:6px;cursor:pointer}
main{max-width:900px;margin:25px auto;background:white;padding:25px;min-height:70vh}
#editor{min-height:60vh}
a{color:#315efb}
</style></head><body>
<header><a href="/">Dashboard</a>
<form method="post" id="saveform" style="display:flex;gap:10px;flex:1;flex-wrap:wrap">
{% csrf_token %}
<input name="title" maxlength="200" value="{{ doc.title }}" {% if not can_edit %}readonly{% endif %}>
<input type="hidden" name="content" id="content">
{% if can_edit %}<button type="submit">Save document</button>{% endif %}
</form>
{% if is_owner %}<a href="/share/{{ doc.pk }}/">Sharing</a>{% endif %}
</header><main>
{% for message in messages %}<p>{{ message }}</p>{% endfor %}
{% if not can_edit %}<p>View-only access</p>{% endif %}
<div id="editor">{{ doc.content|safe }}</div>
</main>
<script src="https://cdn.jsdelivr.net/npm/quill@1.3.7/dist/quill.min.js"></script>
<script>
const canEdit = {{ can_edit|yesno:"true,false" }};
const quill = new Quill('#editor', {
 theme:'snow',
 readOnly:!canEdit,
 modules:{toolbar:canEdit ? [
 [{header:[1,2,3,false]}],
 ['bold','italic','underline'],
 [{list:'ordered'},{list:'bullet'}],
 ['blockquote','clean']
 ] : false}
});
if(canEdit){
 document.getElementById('saveform').addEventListener('submit',function(){
  document.getElementById('content').value=quill.root.innerHTML;
 });
}
</script></body></html>
""",
    "templates/sharing.html": r"""
<!DOCTYPE html><html><head><title>Share {{ doc.title }}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;background:#f4f6fa;padding:30px}
.card{background:white;padding:25px;border-radius:12px;max-width:650px;margin:auto}
input,select{padding:12px;border:1px solid #ddd;border-radius:6px;margin:8px 0;width:100%}
button{padding:12px;background:#315efb;color:white;border:0;border-radius:6px}
a{color:#315efb}
</style></head><body><div class="card">
<a href="/">Dashboard</a><h1>Share document</h1><h3>{{ doc.title }}</h3>
{% for message in messages %}<p>{{ message }}</p>{% endfor %}
<form method="post">{% csrf_token %}
<label>Registered user's email</label><input type="email" name="email" required>
<label>Permission</label><select name="role">
<option value="viewer">Viewer</option><option value="editor">Editor</option>
</select><button type="submit">Share document</button></form>
<h3>People with access</h3><p>Owner: {{ doc.owner.username }}</p>
{% for share in shares %}<p>{{ share.user.email }} - {{ share.get_role_display }}</p>
{% empty %}<p>No one else has access.</p>{% endfor %}
</div></body></html>
"""
}

for name, content in files.items():
    path = BASE / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print("Created:", name)

settings_path = BASE / "config" / "settings.py"
settings = settings_path.read_text(encoding="utf-8")

if "'documents'" not in settings and '"documents"' not in settings:
    settings = settings.replace(
        "INSTALLED_APPS = [",
        "INSTALLED_APPS = [\n    'documents',",
        1
    )

settings = re.sub(
    r"'DIRS':\s*\[\s*\]",
    "'DIRS': [BASE_DIR / 'templates']",
    settings,
    count=1
)

if "LOGIN_URL" not in settings:
    settings += """
LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/login/'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
"""

settings_path.write_text(settings, encoding="utf-8")

root_urls = BASE / "config" / "urls.py"
root_urls.write_text("""from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('documents.urls')),
]
""", encoding="utf-8")

subprocess.run([sys.executable, "-m", "pip", "install", "bleach"], check=True)

with (BASE / "requirements.txt").open("a", encoding="utf-8") as f:
    f.write("\nDjango>=5.2,<7.0\nbleach>=6.0\n")

subprocess.run([sys.executable, "manage.py", "makemigrations", "documents"], check=True)
subprocess.run([sys.executable, "manage.py", "migrate"], check=True)

print("\nSUCCESS: Ajaia Docs application files are ready!")
