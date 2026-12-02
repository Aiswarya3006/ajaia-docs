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
