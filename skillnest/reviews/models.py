from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Review(models.Model):
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews_given",
        null=True,
        blank=True,
    )
    service = models.ForeignKey(
        "gigs.Service",
        on_delete=models.CASCADE,
        related_name="reviews",
        null=True,
        blank=True,
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("reviewer", "service")

    def __str__(self):
        return f"{self.reviewer} - {self.service} ({self.rating}/5)"

    @property
    def user(self):
        return self.reviewer

    @user.setter
    def user(self, value):
        self.reviewer = value

    @property
    def gig(self):
        return self.service

    @gig.setter
    def gig(self, value):
        self.service = value
