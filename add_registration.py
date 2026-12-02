from pathlib import Path
import re

views = Path("documents/views.py")
urls = Path("documents/urls.py")

# 1. Add registration form imports
v = views.read_text(encoding="utf-8")
v = v.replace(
    "from django.contrib.auth.forms import AuthenticationForm",
    "from django.contrib.auth.forms import AuthenticationForm, UserCreationForm\nfrom django import forms"
)

# 2. Add registration form and view
if "def register_view(request):" not in v:
    v += '''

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

    return render(request, "REGISTER_TEMPLATE_PATH", {"form": form})
'''
    # Find the existing login template and use its matching template path
    login_template = next(
        (p for p in Path("documents/templates").rglob("login.html")),
        None
    )
    if not login_template:
        raise SystemExit("ERROR: login.html not found inside documents/templates")

    template_root = Path("documents/templates")
    register_template_name = login_template.relative_to(template_root).with_name("register.html").as_posix()
    v = v.replace("REGISTER_TEMPLATE_PATH", register_template_name)
    views.write_text(v, encoding="utf-8")

    # 3. Create registration page beside login.html
    register_file = login_template.with_name("register.html")
    register_file.write_text("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Create account | Ajaia Docs</title>
<style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;font-family:Inter,Segoe UI,Arial,sans-serif;background:linear-gradient(135deg,#edf4ff,#f8faff);display:flex;align-items:center;justify-content:center;padding:24px;color:#17233c}
.card{width:100%;max-width:460px;background:white;padding:38px;border-radius:22px;box-shadow:0 18px 55px #18345a18}
.brand{font-size:23px;font-weight:800;color:#2459d3;margin-bottom:28px}
h1{font-size:28px;margin:0 0 8px}.sub{color:#718096;margin:0 0 26px}
label{display:block;font-size:14px;font-weight:650;margin:15px 0 7px}
input{width:100%;padding:13px 14px;border:1px solid #dce3ef;border-radius:10px;font-size:15px}
button{width:100%;border:0;border-radius:10px;background:#285bd4;color:white;padding:14px;font-size:16px;font-weight:700;margin-top:22px;cursor:pointer}
.errors{color:#c0392b;font-size:13px;margin-top:5px}.bottom{text-align:center;margin-top:22px;color:#667085;font-size:14px}
a{color:#285bd4;text-decoration:none;font-weight:700}.help{font-size:12px;color:#7b8799;margin-top:5px}
</style>
</head>
<body><main class="card">
<div class="brand">✦ Ajaia Docs</div>
<h1>Create your account</h1>
<p class="sub">Join your workspace and start collaborating.</p>
<form method="post">
{% csrf_token %}
<label for="id_username">Username</label>
{{ form.username }}
{% for error in form.username.errors %}<div class="errors">{{ error }}</div>{% endfor %}
<label for="id_email">Email address</label>
{{ form.email }}
{% for error in form.email.errors %}<div class="errors">{{ error }}</div>{% endfor %}
<label for="id_password1">Password</label>
{{ form.password1 }}
<div class="help">Use a strong password that you have not used elsewhere.</div>
{% for error in form.password1.errors %}<div class="errors">{{ error }}</div>{% endfor %}
<label for="id_password2">Confirm password</label>
{{ form.password2 }}
{% for error in form.password2.errors %}<div class="errors">{{ error }}</div>{% endfor %}
{% for error in form.non_field_errors %}<div class="errors">{{ error }}</div>{% endfor %}
<button type="submit">Create account</button>
</form>
<div class="bottom">Already have an account? <a href="{% url 'login' %}">Sign in</a></div>
</main></body></html>
""", encoding="utf-8")

# 4. Add registration URL
u = urls.read_text(encoding="utf-8")
if 'name="register"' not in u:
    u = u.replace(
        "urlpatterns = [",
        'urlpatterns = [\n    path("register/", views.register_view, name="register"),'
    )
    urls.write_text(u, encoding="utf-8")

# 5. Add Create account link to the existing login page
login_text = login_template.read_text(encoding="utf-8")
if "Create an account" not in login_text:
    link = """
<div style="text-align:center;margin-top:20px;color:#667085;font-size:14px">
    New to Ajaia Docs? <a href="{% url 'register' %}" style="color:#285bd4;font-weight:700;text-decoration:none">Create an account</a>
</div>
"""
    if re.search(r"</body>", login_text, re.IGNORECASE):
        login_text = re.sub(r"</body>", link + "</body>", login_text, count=1, flags=re.IGNORECASE)
    else:
        login_text += link
    login_template.write_text(login_text, encoding="utf-8")

print("REGISTRATION FEATURE ADDED")
print("Register URL: http://127.0.0.1:8000/register/")
