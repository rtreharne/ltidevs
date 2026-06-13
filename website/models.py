from django.db import models
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Product(TimeStampedModel):
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    short_summary = models.CharField(max_length=240)
    description = models.TextField()
    audience = models.CharField(max_length=180, blank=True)
    compatibility_notes = models.CharField(max_length=240, blank=True)
    accent = models.CharField(max_length=24, default="#0f8b8d")
    image = models.ImageField(upload_to="products/", blank=True)
    pilot_message = models.CharField(
        max_length=180,
        default="Pilot with a small group of students for up to a year, free.",
    )
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class ProductDocument(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="documents", blank=True, null=True)
    title = models.CharField(max_length=180)
    file = models.FileField(upload_to="documents/")
    approved_for_chatbot = models.BooleanField(default=False)
    openai_file_id = models.CharField(max_length=120, blank=True)
    openai_vector_store_id = models.CharField(max_length=120, blank=True)
    last_synced_at = models.DateTimeField(blank=True, null=True)
    sync_error = models.TextField(blank=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title


class SecurityNote(TimeStampedModel):
    title = models.CharField(max_length=140)
    body = models.TextField()
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self):
        return self.title


class FAQ(TimeStampedModel):
    question = models.CharField(max_length=220)
    answer = models.TextField()
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ["sort_order", "question"]

    def __str__(self):
        return self.question


class SiteSettings(TimeStampedModel):
    site_name = models.CharField(max_length=120, default="LTI Developers")
    hero_title = models.CharField(max_length=180, default="Custom integrations for virtual learning environments.")
    hero_body = models.TextField(
        default=(
            "We design and build reliable LTI, LMS and VLE integrations that connect "
            "teaching platforms, learning data, and specialist tools without adding noise."
        )
    )
    chatbot_intro = models.CharField(
        max_length=220,
        default="Ask about our products, pilots, security approach, or custom VLE integration work.",
    )
    contact_email = models.EmailField(default="hello@ltidevs.com")
    openai_vector_store_id = models.CharField(max_length=120, blank=True)

    class Meta:
        verbose_name = "site settings"
        verbose_name_plural = "site settings"

    def __str__(self):
        return self.site_name

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class ContactEnquiry(TimeStampedModel):
    EXISTING_PRODUCT = "existing_product"
    PRODUCT_PILOT = "product_pilot"
    CUSTOM_INTEGRATION = "custom_integration"
    SECURITY = "security"
    PARTNERSHIP = "partnership"
    GENERAL = "general"

    ENQUIRY_TYPES = [
        (EXISTING_PRODUCT, "Existing product"),
        (PRODUCT_PILOT, "Product pilot"),
        (CUSTOM_INTEGRATION, "Custom integration"),
        (SECURITY, "Security / data question"),
        (PARTNERSHIP, "Partnership"),
        (GENERAL, "General"),
    ]

    enquiry_type = models.CharField(max_length=40, choices=ENQUIRY_TYPES)
    related_product = models.ForeignKey(Product, on_delete=models.SET_NULL, blank=True, null=True)
    name = models.CharField(max_length=140)
    organization = models.CharField(max_length=180)
    role = models.CharField(max_length=140, blank=True)
    email = models.EmailField()
    message = models.TextField()
    consent = models.BooleanField(default=False)
    is_handled = models.BooleanField(default=False)
    handled_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "contact enquiries"

    def __str__(self):
        return f"{self.get_enquiry_type_display()} from {self.name}"
