from django.contrib import admin, messages

from .models import ContactEnquiry, FAQ, Product, ProductDocument, SecurityNote, SiteSettings
from .services.openai_knowledge import sync_document_to_openai


class ProductDocumentInline(admin.TabularInline):
    model = ProductDocument
    extra = 0
    fields = ("title", "file", "approved_for_chatbot", "last_synced_at", "sync_error")
    readonly_fields = ("last_synced_at", "sync_error")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "is_published", "sort_order", "updated_at")
    list_filter = ("is_published",)
    search_fields = ("title", "short_summary", "description", "compatibility_notes")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProductDocumentInline]


@admin.action(description="Sync approved documents to OpenAI")
def sync_documents(modeladmin, request, queryset):
    synced = 0
    failed = 0
    for document in queryset:
        ok, message = sync_document_to_openai(document)
        if ok:
            synced += 1
        else:
            failed += 1
            modeladmin.message_user(request, f"{document.title}: {message}", messages.WARNING)
    modeladmin.message_user(request, f"Synced {synced} document(s); {failed} failed.")


@admin.register(ProductDocument)
class ProductDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "product", "approved_for_chatbot", "last_synced_at")
    list_filter = ("approved_for_chatbot", "product")
    search_fields = ("title", "product__title")
    readonly_fields = ("openai_file_id", "openai_vector_store_id", "last_synced_at", "sync_error")
    actions = [sync_documents]


@admin.register(SecurityNote)
class SecurityNoteAdmin(admin.ModelAdmin):
    list_display = ("title", "is_published", "sort_order")
    list_filter = ("is_published",)
    search_fields = ("title", "body")


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "is_published", "sort_order")
    list_filter = ("is_published",)
    search_fields = ("question", "answer")


@admin.register(ContactEnquiry)
class ContactEnquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "enquiry_type", "related_product", "is_handled", "created_at")
    list_filter = ("enquiry_type", "is_handled", "created_at")
    search_fields = ("name", "organization", "email", "message")
    readonly_fields = ("created_at", "updated_at")


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Site copy", {"fields": ("site_name", "hero_title", "hero_body", "chatbot_intro", "contact_email")}),
        ("OpenAI", {"fields": ("openai_vector_store_id",)}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()
