import bleach
from django import forms
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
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


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.email = form.cleaned_data["email"]
        user.save()
        login(request, user)
        messages.success(request, "Your account has been created.")
        return redirect("dashboard")

    return render(request, "register.html", {"form": form})
