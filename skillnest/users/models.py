from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CLIENT = "client", "Client"
        FREELANCER = "freelancer", "Freelancer"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CLIENT)
    profile_photo = models.ImageField(upload_to="profiles/photos/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    @property
    def is_client(self):
        return self.role in {self.Role.CLIENT, "buyer"}

    @property
    def is_freelancer(self):
        return self.role in {self.Role.FREELANCER, "seller"}

    @property
    def is_seller(self):
        return self.is_freelancer

    @is_seller.setter
    def is_seller(self, value):
        self.role = self.Role.FREELANCER if value else self.Role.CLIENT

    def __str__(self):
        return self.username

    def save(self, *args, **kwargs):
        # Backward compatibility for old role values used before rename.
        if self.role == "seller":
            self.role = self.Role.FREELANCER
        elif self.role == "buyer":
            self.role = self.Role.CLIENT
        super().save(*args, **kwargs)


class FreelancerProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="freelancer_profile"
    )
    bio = models.TextField(blank=True)
    skills = models.TextField(
        blank=True, help_text="Comma-separated skills, e.g. Python, Django, React"
    )
    resume = models.FileField(upload_to="freelancers/resumes/", blank=True, null=True)
    portfolio_file = models.FileField(
        upload_to="freelancers/portfolio/files/", blank=True, null=True
    )
    portfolio_image = models.ImageField(
        upload_to="freelancers/portfolio/images/", blank=True, null=True
    )
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.user_id and not self.user.is_freelancer:
            raise ValidationError("Only freelancer accounts can have a freelancer profile.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} profile"


class PortfolioItem(models.Model):
    profile = models.ForeignKey(
        FreelancerProfile, on_delete=models.CASCADE, related_name="portfolio_items"
    )
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to="freelancers/portfolio/items/", blank=True, null=True)
    image = models.ImageField(upload_to="freelancers/portfolio/items/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Notification(models.Model):
    class Type(models.TextChoices):
        PROPOSAL_RECEIVED = "proposal_received", "Proposal Received"
        PROPOSAL_ACCEPTED = "proposal_accepted", "Proposal Accepted"
        PROPOSAL_REJECTED = "proposal_rejected", "Proposal Rejected"
        PROJECT_UPDATED = "project_updated", "Project Updated"
        CONTRACT_UPDATED = "contract_updated", "Contract Updated"

    recipient = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="notifications"
    )
    notification_type = models.CharField(max_length=30, choices=Type.choices)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="notifications",
    )
    proposal = models.ForeignKey(
        "projects.Proposal",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="notifications",
    )
    contract = models.ForeignKey(
        "orders.Contract",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="notifications",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.recipient.username} - {self.title}"
