from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Registration(models.Model):
    password = models.CharField(max_length=50, null=True)
    phone = models.CharField(max_length=15, blank=True, null = True)
    current_location = models.TextField(null = True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True)
    zip_code = models.CharField(max_length=10, null = True)
    user_role = models.CharField(max_length = 10, null = True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True)
    is_verified = models.BooleanField(default=False, null = True)

    def __str__(self):
        return self.user.username


class SkillCategory(models.Model):
    name = models.CharField(max_length=100, null = True)
    description = models.TextField(blank=True, null = True)

    def __str__(self):
        return self.name


class Skill(models.Model):
    title = models.CharField(max_length=150, null = True)
    description = models.TextField(null = True)
    price = models.DecimalField(max_digits=8, decimal_places=2, null = True)
    is_available = models.BooleanField(default=True, null = True)
    worker = models.ForeignKey(Registration, on_delete=models.CASCADE, related_name='skills', null = True)
    category = models.ForeignKey(SkillCategory, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.worker.user.username}"


class Booking(models.Model):
    start_time = models.DateTimeField(null = True)
    end_time = models.DateTimeField(null=True)
    status = models.CharField(max_length=20, null=True)
    user = models.ForeignKey(Registration, on_delete=models.CASCADE, null=True, related_name='bookings')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} → {self.skill} ({self.status})"


class Message(models.Model):
    message = models.TextField(null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False, null=True)
    sender = models.ForeignKey(Registration, on_delete=models.CASCADE, null=True, related_name='sent_messages')
    receiver = models.ForeignKey(Registration, on_delete=models.CASCADE, null=True, related_name='received_messages')
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return f"Message from {self.sender} to {self.receiver}"


class Review(models.Model):
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)], null=True
    )
    comment = models.TextField(blank=True, null=True)
    reviewer = models.ForeignKey(Registration, on_delete=models.CASCADE, null=True, related_name='reviews_given')
    worker = models.ForeignKey(Registration, on_delete=models.CASCADE, null=True, related_name='reviews_received')
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.rating} ⭐ - {self.worker.user.username}"


class Notification(models.Model):
    message = models.CharField(max_length=255, null=True)
    is_read = models.BooleanField(default=False, null=True)
    user = models.ForeignKey(Registration, on_delete=models.CASCADE, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.user.username}"


class SkillView(models.Model):
    viewed_at = models.DateTimeField(auto_now_add=True)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, null=True)
