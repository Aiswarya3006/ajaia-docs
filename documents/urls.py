from django.urls import path
from . import views

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("", views.dashboard, name="dashboard"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("create/", views.create_document, name="create_document"),
    path("document/<int:pk>/", views.editor, name="editor"),
    path("upload/", views.upload_document, name="upload_document"),
    path("share/<int:pk>/", views.sharing, name="sharing"),
    path("delete/<int:pk>/", views.delete_document, name="delete_document"),
]
