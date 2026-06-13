from django.core.management.base import BaseCommand

from website.models import ProductDocument
from website.services.openai_knowledge import sync_document_to_openai


class Command(BaseCommand):
    help = "Sync approved product/company documents to OpenAI file search."

    def handle(self, *args, **options):
        documents = ProductDocument.objects.filter(approved_for_chatbot=True)
        synced = 0
        failed = 0
        for document in documents:
            ok, message = sync_document_to_openai(document)
            if ok:
                synced += 1
                self.stdout.write(self.style.SUCCESS(f"Synced {document.title}"))
            else:
                failed += 1
                self.stdout.write(self.style.WARNING(f"Skipped {document.title}: {message}"))
        self.stdout.write(f"Complete. Synced {synced}; failed/skipped {failed}.")
