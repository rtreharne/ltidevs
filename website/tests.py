import json

from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import ContactEnquiry, Product, ProductDocument


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    RATELIMIT_ENABLE=False,
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    },
)
class WebsiteTests(TestCase):
    def test_homepage_renders_seedless_site(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Custom integrations")
        self.assertContains(response, "for virtual learning")
        self.assertContains(response, "environments.")
        self.assertContains(response, "Tell us what you want to connect.")

    def test_only_published_products_are_visible(self):
        Product.objects.create(
            title="Published connector",
            short_summary="Visible summary",
            description="Visible description",
            is_published=True,
        )
        Product.objects.create(
            title="Hidden connector",
            short_summary="Hidden summary",
            description="Hidden description",
            is_published=False,
        )

        response = self.client.get(reverse("home"))
        self.assertContains(response, "Published connector")
        self.assertNotContains(response, "Hidden connector")
        self.assertContains(response, "Pilot with a small group of students for up to a year, free.")

    def test_contact_submission_saves_and_sends_email(self):
        response = self.client.post(
            reverse("home"),
            {
                "enquiry_type": ContactEnquiry.CUSTOM_INTEGRATION,
                "name": "Alex Smith",
                "organization": "Example University",
                "role": "Digital learning lead",
                "email": "alex@example.edu",
                "message": "We need a VLE integration.",
                "consent": "on",
            },
        )

        self.assertRedirects(response, "/#contact")
        self.assertEqual(ContactEnquiry.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Example University", mail.outbox[0].body)

    def test_chat_endpoint_validates_empty_message(self):
        response = self.client.post(reverse("chat"), data=json.dumps({"message": ""}), content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_chat_endpoint_returns_fallback_without_api_key(self):
        response = self.client.post(reverse("chat"), data=json.dumps({"message": "What do you build?"}), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("answer", response.json())
        self.assertFalse(response.json()["used_openai"])

    def test_document_model_stores_upload_metadata(self):
        product = Product.objects.create(
            title="Documented product",
            short_summary="Summary",
            description="Description",
        )
        document = ProductDocument.objects.create(
            product=product,
            title="Pilot guide",
            file=SimpleUploadedFile("pilot.txt", b"Pilot notes"),
            approved_for_chatbot=True,
        )

        self.assertEqual(document.product, product)
        self.assertTrue(document.approved_for_chatbot)

# Create your tests here.
