from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import ProductDocument
from .services.openai_knowledge import sync_document_to_openai


@receiver(post_save, sender=ProductDocument)
def sync_approved_document(sender, instance, created, **kwargs):
    if not settings.OPENAI_API_KEY:
        return
    if not instance.approved_for_chatbot:
        return
    if instance.openai_file_id:
        return
    sync_document_to_openai(instance)
