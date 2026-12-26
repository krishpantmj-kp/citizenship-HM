from django import forms
from core.models import ContactMessage
from notices.models import AdmissionInquiry


class AdmissionInquiryForm(forms.ModelForm):
    # Simple honeypot field for spam protection
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = AdmissionInquiry
        fields = [
            "student_name",
            "phone",
            "email",
            "interested_program",
            "previous_education",
            "message",
        ]
        widgets = {
            "student_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Your full name"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., 98XXXXXXXX"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "you@example.com"}),
            "interested_program": forms.Select(attrs={"class": "form-control"}),
            "previous_education": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., +2 / SEE / Equivalent"}),
            "message": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Any questions about admission, eligibility, or schedule..."}),
        }

    def clean_website(self):
        value = self.cleaned_data.get("website")
        if value:
            raise forms.ValidationError("Spam detected.")
        return value


class ContactMessageForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Optional phone number"}),
            "subject": forms.TextInput(attrs={"class": "form-control", "placeholder": "How can we help you?"}),
            "message": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Write your message..."}),
        }

    def clean_website(self):
        value = self.cleaned_data.get("website")
        if value:
            raise forms.ValidationError("Spam detected.")
        return value
