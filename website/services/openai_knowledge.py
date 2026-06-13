from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from django.conf import settings
from django.utils import timezone

from openai import OpenAI

from website.models import FAQ, Product, ProductDocument, SecurityNote, SiteSettings


@dataclass
class ChatResult:
    answer: str
    used_openai: bool = False


def _client():
    if not settings.OPENAI_API_KEY:
        return None
    return OpenAI(api_key=settings.OPENAI_API_KEY)


def _site_context():
    site = SiteSettings.load()
    products = Product.objects.filter(is_published=True)
    notes = SecurityNote.objects.filter(is_published=True)
    faqs = FAQ.objects.filter(is_published=True)

    blocks = [
        f"Company: {site.site_name}",
        f"Hero: {site.hero_title}",
        f"Company summary: {site.hero_body}",
        "Every visible product offers: Pilot with a small group of students for up to a year, free.",
    ]
    for product in products:
        blocks.append(
            "\n".join(
                [
                    f"Product: {product.title}",
                    f"Summary: {product.short_summary}",
                    f"Description: {product.description}",
                    f"Audience: {product.audience}",
                    f"Compatibility: {product.compatibility_notes}",
                    f"Pilot: {product.pilot_message}",
                ]
            )
        )
    for note in notes:
        blocks.append(f"Security note: {note.title}\n{note.body}")
    for faq in faqs:
        blocks.append(f"FAQ: {faq.question}\n{faq.answer}")
    return "\n\n".join(blocks)


def _vector_store_id():
    site = SiteSettings.load()
    return site.openai_vector_store_id or settings.OPENAI_VECTOR_STORE_ID


def answer_chat_question(message: str) -> ChatResult:
    context = _site_context()
    client = _client()
    instructions = (
        "You are the public website assistant for LTI Developers. "
        "Answer only from the supplied company context and approved retrieved files. "
        "Do not invent pricing, contract terms, certifications, legal commitments, or security guarantees. "
        "If the answer is not available, say that you do not have that detail and suggest using the contact form. "
        "Keep answers concise, practical, and reassuring."
    )

    if not client:
        return ChatResult(
            "I can answer from the published site once the OpenAI API key is configured. "
            "For now, please use the contact form and LTI Developers will follow up.",
            used_openai=False,
        )

    input_items = [
        {"role": "system", "content": [{"type": "input_text", "text": f"{instructions}\n\nApproved site context:\n{context}"}]},
        {"role": "user", "content": [{"type": "input_text", "text": message}]},
    ]
    create_kwargs = {
        "model": settings.OPENAI_MODEL,
        "input": input_items,
    }
    vector_store_id = _vector_store_id()
    if vector_store_id:
        create_kwargs["tools"] = [{"type": "file_search", "vector_store_ids": [vector_store_id]}]

    try:
        response = client.responses.create(**create_kwargs)
    except Exception:
        return ChatResult(
            "I could not reach the assistant just now. Please use the contact form and we will respond directly.",
            used_openai=False,
        )

    answer = getattr(response, "output_text", "") or ""
    if not answer:
        answer = "I do not have that detail in the approved site content. Please use the contact form and we will follow up."
    return ChatResult(answer=answer.strip(), used_openai=True)


def ensure_vector_store(client) -> str:
    site = SiteSettings.load()
    if site.openai_vector_store_id:
        return site.openai_vector_store_id
    if settings.OPENAI_VECTOR_STORE_ID:
        site.openai_vector_store_id = settings.OPENAI_VECTOR_STORE_ID
        site.save(update_fields=["openai_vector_store_id", "updated_at"])
        return settings.OPENAI_VECTOR_STORE_ID

    vector_store = client.vector_stores.create(name="LTI Developers public knowledge")
    site.openai_vector_store_id = vector_store.id
    site.save(update_fields=["openai_vector_store_id", "updated_at"])
    return vector_store.id


def sync_document_to_openai(document: ProductDocument) -> tuple[bool, str]:
    if not document.approved_for_chatbot:
        return False, "Document is not approved for chatbot use."
    if not settings.OPENAI_API_KEY:
        return False, "OPENAI_API_KEY is not configured."
    if not document.file:
        return False, "Document has no uploaded file."

    client = _client()
    path = Path(document.file.path)
    if not path.exists():
        return False, "Uploaded file is missing from disk."

    try:
        vector_store_id = ensure_vector_store(client)
        with path.open("rb") as handle:
            uploaded = client.files.create(file=handle, purpose="assistants")
        client.vector_stores.files.create(vector_store_id=vector_store_id, file_id=uploaded.id)
    except Exception as exc:
        document.sync_error = str(exc)
        document.save(update_fields=["sync_error", "updated_at"])
        return False, str(exc)

    document.openai_file_id = uploaded.id
    document.openai_vector_store_id = vector_store_id
    document.last_synced_at = timezone.now()
    document.sync_error = ""
    document.save(
        update_fields=[
            "openai_file_id",
            "openai_vector_store_id",
            "last_synced_at",
            "sync_error",
            "updated_at",
        ]
    )
    return True, "Synced"
