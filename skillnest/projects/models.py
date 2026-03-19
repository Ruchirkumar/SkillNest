from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Project(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        ASSIGNED = "assigned", "Assigned"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="projects_posted"
    )
    assigned_freelancer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="projects_assigned",
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    budget_min = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    budget_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    deadline = models.DateField(null=True, blank=True)
    required_skills = models.TextField(
        blank=True, help_text="Comma-separated skills, e.g. Django, UI Design, SEO"
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        if self.client_id and not self.client.is_client:
            raise ValidationError("Only client accounts can post projects.")
        if (
            self.assigned_freelancer_id
            and not self.assigned_freelancer.is_freelancer
        ):
            raise ValidationError("Assigned account must be a freelancer.")
        if self.budget_min and self.budget_max and self.budget_min > self.budget_max:
            raise ValidationError("Minimum budget cannot be higher than maximum budget.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ProjectRequirementFile(models.Model):
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="requirement_files"
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="uploaded_requirements"
    )
    file = models.FileField(upload_to="projects/requirements/")
    note = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def clean(self):
        if self.project_id and self.uploaded_by_id != self.project.client_id:
            raise ValidationError("Only the project client can upload requirement files.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Requirement file for {self.project.title}"


class Proposal(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"

    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="proposals"
    )
    freelancer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="proposals_submitted"
    )
    proposed_price = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_time_days = models.PositiveIntegerField()
    proposal_text = models.TextField()
    attachment = models.FileField(upload_to="projects/proposals/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("project", "freelancer")
        ordering = ["-created_at"]

    def clean(self):
        if self.project_id and self.freelancer_id:
            if not self.freelancer.is_freelancer:
                raise ValidationError("Only freelancer accounts can submit proposals.")
            if self.project.client_id == self.freelancer_id:
                raise ValidationError("Project owner cannot submit a proposal to own project.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Proposal by {self.freelancer} for {self.project}"
