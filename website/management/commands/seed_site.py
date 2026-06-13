from django.core.management.base import BaseCommand

from website.models import FAQ, Product, SecurityNote, SiteSettings


class Command(BaseCommand):
    help = "Seed editable starter content for the LTI Developers website."

    def handle(self, *args, **options):
        SiteSettings.load()

        products = [
            {
                "title": "Assessment Launch Connector",
                "short_summary": "Secure LTI launches from a VLE into specialist assessment tools.",
                "description": (
                    "A launch and roster integration pattern for assessment platforms that need reliable course, "
                    "role, and context data without manual setup for teaching teams."
                ),
                "audience": "Assessment vendors, universities, and digital learning teams",
                "compatibility_notes": "Designed for LTI-capable VLEs including Moodle, Canvas, Blackboard and Brightspace.",
                "accent": "#0f8b8d",
                "sort_order": 10,
            },
            {
                "title": "Learning Data Bridge",
                "short_summary": "Move useful learning events between platforms without exposing unnecessary data.",
                "description": (
                    "A careful data bridge for institutions that need selected learning events, enrolments, or outcomes "
                    "to flow between systems with clear boundaries and review points."
                ),
                "audience": "Institutions connecting learning platforms and internal services",
                "compatibility_notes": "Built around scoped APIs, LTI services, CSV fallback paths, and institution review.",
                "accent": "#2563eb",
                "sort_order": 20,
            },
            {
                "title": "Pilot Integration Pack",
                "short_summary": "A fast, low-risk way to test a new education tool with a small cohort.",
                "description": (
                    "A pilot-ready integration package for vendors or institutions that want a controlled rollout, "
                    "clean onboarding, and evidence before wider adoption."
                ),
                "audience": "Product teams preparing institutional pilots",
                "compatibility_notes": "Suitable for small cohorts, sandbox VLEs, and staged production pilots.",
                "accent": "#7c3aed",
                "sort_order": 30,
            },
        ]
        for product in products:
            Product.objects.update_or_create(title=product["title"], defaults=product)

        notes = [
            ("Data minimisation", "Integrations are designed around the smallest practical set of learner, course, and launch data."),
            ("Institution-controlled rollout", "Pilot and production launches can be scoped to selected modules, users, or cohorts."),
            ("Secure transport", "Connections are designed for encrypted transport and platform-supported authentication flows."),
            ("Reviewable integration design", "We document what data is used, why it is needed, and where it moves before rollout."),
        ]
        for index, (title, body) in enumerate(notes, start=1):
            SecurityNote.objects.update_or_create(title=title, defaults={"body": body, "sort_order": index * 10})

        faqs = [
            (
                "Can we pilot before procurement?",
                "Yes. Every visible product can be piloted with a small group of students for up to a year, free.",
            ),
            (
                "Do you only build LTI tools?",
                "No. LTI is a common route, but we also build API, roster, reporting, and workflow integrations around VLEs.",
            ),
            (
                "Can you work with our existing vendor?",
                "Yes. We can work with institutions, vendors, or both, depending on the integration and data responsibilities.",
            ),
        ]
        for index, (question, answer) in enumerate(faqs, start=1):
            FAQ.objects.update_or_create(question=question, defaults={"answer": answer, "sort_order": index * 10})

        self.stdout.write(self.style.SUCCESS("Seeded LTI Developers starter content."))
