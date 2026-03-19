from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Contract(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="contracts_as_client"
    )
    freelancer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="contracts_as_freelancer",
    )
    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="contracts",
    )
    proposal = models.OneToOneField(
        "projects.Proposal",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="contract",
    )
    service = models.ForeignKey(
        "gigs.Service",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="contracts",
    )
    title = models.CharField(max_length=200)
    scope = models.TextField()
    agreed_amount = models.DecimalField(max_digits=10, decimal_places=2)
    start_date = models.DateField(blank=True, null=True)
    due_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        if self.client_id and not self.client.is_client:
            raise ValidationError("Contract client must have client role.")
        if self.freelancer_id and not self.freelancer.is_freelancer:
            raise ValidationError("Contract freelancer must have freelancer role.")
        if self.client_id and self.freelancer_id and self.client_id == self.freelancer_id:
            raise ValidationError("Client and freelancer must be different users.")
        if not any([self.project_id, self.proposal_id, self.service_id]):
            raise ValidationError(
                "Contract must be linked to a project, proposal, or service."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Contract #{self.pk} - {self.title}"


class ContractFile(models.Model):
    class FileType(models.TextChoices):
        REQUIREMENT = "requirement", "Requirement"
        DELIVERABLE = "deliverable", "Deliverable"
        SUPPORTING = "supporting", "Supporting"

    contract = models.ForeignKey(
        Contract, on_delete=models.CASCADE, related_name="files"
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="contract_files"
    )
    file_type = models.CharField(max_length=20, choices=FileType.choices)
    file = models.FileField(upload_to="contracts/files/")
    note = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def clean(self):
        if self.contract_id and self.uploaded_by_id not in {
            self.contract.client_id,
            self.contract.freelancer_id,
        }:
            raise ValidationError("Only contract participants can upload files.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_file_type_display()} file for contract #{self.contract_id}"


class ContractMessage(models.Model):
    contract = models.ForeignKey(
        Contract, on_delete=models.CASCADE, related_name="messages"
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="contract_messages"
    )
    body = models.TextField(max_length=2000)
    attachment = models.FileField(
        upload_to="contracts/messages/", blank=True, null=True
    )
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sent_at"]

    def clean(self):
        if self.contract_id and self.sender_id not in {
            self.contract.client_id,
            self.contract.freelancer_id,
        }:
            raise ValidationError("Only contract participants can send messages.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Message in contract #{self.contract_id}"
