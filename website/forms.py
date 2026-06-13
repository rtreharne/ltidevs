from django import forms

from .models import ContactEnquiry, Product


class ContactEnquiryForm(forms.ModelForm):
    consent = forms.BooleanField(
        label="I agree to be contacted about this enquiry.",
        error_messages={"required": "Please confirm that we can contact you about this enquiry."},
    )

    class Meta:
        model = ContactEnquiry
        fields = [
            "enquiry_type",
            "related_product",
            "name",
            "organization",
            "role",
            "email",
            "message",
            "consent",
        ]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["related_product"].queryset = Product.objects.filter(is_published=True)
        self.fields["related_product"].required = False
        self.fields["related_product"].empty_label = "No specific product"
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "field-control")
