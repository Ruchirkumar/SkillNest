from django import forms

from .models import Contract, ContractMessage


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Contract
        fields = ("scope",)
        widgets = {
            "scope": forms.Textarea(
                attrs={"rows": 4, "placeholder": "Describe your requirements clearly."}
            )
        }


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Contract
        fields = ("status",)


class OrderMessageForm(forms.ModelForm):
    class Meta:
        model = ContractMessage
        fields = ("body",)
        widgets = {
            "body": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Write a message..."}
            )
        }
