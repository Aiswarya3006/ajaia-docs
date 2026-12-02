from pathlib import Path

views = Path("documents/views.py")
urls = Path("documents/urls.py")
login_page = Path("templates/login.html")
register_page = Path("templates/register.html")

v = views.read_text(encoding="utf-8")

if "from django.contrib.auth.forms import AuthenticationForm, UserCreationForm" not in v:
    v = v.replace(
        "from django.contrib.auth.forms import AuthenticationForm",
        "from django.contrib.auth.forms import AuthenticationForm, UserCreationForm"
    )

if "from django import forms" not in v:
    v = v.replace("import bleach", "import bleach\nfrom django import forms")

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

    return render(request, "register.html", {"form": form})
'''

views.write_text(v, encoding="utf-8")

u = urls.read_text(encoding="utf-8")
if 'name="register"' not in u:
    u = u.replace(
        "urlpatterns = [",
        'urlpatterns = [\n    path("register/", views.register_view, name="register"),'
    )
urls.write_text(u, encoding="utf-8")

register_page.write_text("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Create Account | Ajaia Docs</title>
<style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;background:#f1f5ff;font-family:Arial,sans-serif;display:flex;align-items:center;justify-content:center;padding:20px;color:#17233c}
.card{background:white;width:100%;max-width:460px;padding:38px;border-radius:20px;box-shadow:0 15px 45px #1b37601c}
.brand{font-size:23px;font-weight:bold;color:#285bd4;margin-bottom:25px}
h1{margin:0 0 8px;font-size:28px}.sub{color:#718096;margin-bottom:25px}
label{display:block;font-weight:600;font-size:14px;margin:15px 0 7px}
input{width:100%;padding:13px;border:1px solid #dce3ef;border-radius:9px;font-size:15px}
button{width:100%;padding:14px;border:0;border-radius:9px;background:#285bd4;color:white;font-size:16px;font-weight:bold;margin-top:23px;cursor:pointer}
a{color:#285bd4;text-decoration:none;font-weight:bold}.errors{color:#c0392b;font-size:13px;margin-top:5px}
.bottom{text-align:center;margin-top:22px;color:#718096;font-size:14px}
</style>
</head>
<body>
<main class="card">
<div class="brand">✦ Ajaia Docs</div>
<h1>Create your account</h1>
<p class="sub">Join your workspace and start collaborating.</p>
<form method="post">
{% csrf_token %}
<label for="{{ form.username.id_for_label }}">Username</label>
{{ form.username }}
{% for error in form.username.errors %}<div class="errors">{{ error }}</div>{% endfor %}
<label for="{{ form.email.id_for_label }}">Email address</label>
{{ form.email }}
{% for error in form.email.errors %}<div class="errors">{{ error }}</div>{% endfor %}
<label for="{{ form.password1.id_for_label }}">Password</label>
{{ form.password1 }}
{% for error in form.password1.errors %}<div class="errors">{{ error }}</div>{% endfor %}
<label for="{{ form.password2.id_for_label }}">Confirm password</label>
{{ form.password2 }}
{% for error in form.password2.errors %}<div class="errors">{{ error }}</div>{% endfor %}
{% for error in form.non_field_errors %}<div class="errors">{{ error }}</div>{% endfor %}
<button type="submit">Create account</button>
</form>
<div class="bottom">Already have an account? <a href="{% url 'login' %}">Sign in</a></div>
</main>
</body>
</html>
""", encoding="utf-8")

login_html = login_page.read_text(encoding="utf-8")
if "Create an account" not in login_html:
    link = """
<p style="text-align:center;margin-top:20px;color:#667085">
New to Ajaia Docs? <a href="{% url 'register' %}" style="color:#285bd4;font-weight:bold;text-decoration:none">Create an account</a>
</p>
"""
    login_html = login_html.replace("</body>", link + "\n</body>")
    login_page.write_text(login_html, encoding="utf-8")

print("SUCCESS: Registration feature added.")
print("Open http://127.0.0.1:8000/register/")
