import json

from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from .forms import ContactEnquiryForm
from .models import FAQ, Product, SecurityNote, SiteSettings
from .services.openai_knowledge import answer_chat_question


def home(request):
    site_settings = SiteSettings.load()
    if request.method == "POST":
        form = ContactEnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save()
            _send_contact_email(enquiry, site_settings)
            messages.success(request, "Thanks. Your enquiry has been saved and we will respond directly.")
            return redirect("/#contact")
        messages.error(request, "Please check the highlighted fields.")
    else:
        form = ContactEnquiryForm()

    context = {
        "site_settings": site_settings,
        "products": Product.objects.filter(is_published=True),
        "security_notes": SecurityNote.objects.filter(is_published=True),
        "faqs": FAQ.objects.filter(is_published=True),
        "form": form,
    }
    return render(request, "website/home.html", context)


def _send_contact_email(enquiry, site_settings):
    subject = f"LTI Developers enquiry: {enquiry.get_enquiry_type_display()}"
    product = enquiry.related_product.title if enquiry.related_product else "No specific product"
    body = "\n".join(
        [
            f"Name: {enquiry.name}",
            f"Organization: {enquiry.organization}",
            f"Role: {enquiry.role or '-'}",
            f"Email: {enquiry.email}",
            f"Type: {enquiry.get_enquiry_type_display()}",
            f"Product: {product}",
            "",
            enquiry.message,
        ]
    )
    recipient = site_settings.contact_email or settings.CONTACT_RECIPIENT_EMAIL
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [recipient], fail_silently=False)
    except Exception:
        pass


@require_POST
@ratelimit(key="ip", rate="6/m", block=True)
def chat(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON."}, status=400)

    message = str(payload.get("message", "")).strip()
    if not message:
        return JsonResponse({"error": "Please enter a question."}, status=400)
    if len(message) > settings.CHAT_MAX_MESSAGE_LENGTH:
        return JsonResponse({"error": "Please keep the question shorter."}, status=400)

    ip = request.META.get("HTTP_X_FORWARDED_FOR", request.META.get("REMOTE_ADDR", "unknown")).split(",")[0]
    rate_key = f"chat-rate:{ip}"
    if cache.get(rate_key):
        return JsonResponse({"error": "Please wait a moment before asking another question."}, status=429)
    cache.set(rate_key, True, settings.CHAT_RATE_LIMIT_SECONDS)

    result = answer_chat_question(message)
    return JsonResponse({"answer": result.answer, "used_openai": result.used_openai})
