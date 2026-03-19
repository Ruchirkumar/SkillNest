from django.contrib import admin

from .models import Contract, ContractFile, ContractMessage


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "client", "freelancer", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("title", "client__username", "freelancer__username")


@admin.register(ContractFile)
class ContractFileAdmin(admin.ModelAdmin):
    list_display = ("id", "contract", "file_type", "uploaded_by", "uploaded_at")
    list_filter = ("file_type", "uploaded_at")
    search_fields = ("contract__title", "uploaded_by__username")


@admin.register(ContractMessage)
class ContractMessageAdmin(admin.ModelAdmin):
    list_display = ("id", "contract", "sender", "sent_at")
    search_fields = ("contract__title", "sender__username", "body")
