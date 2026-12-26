from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class SiteSettings(models.Model):
    site_name = models.CharField(
        max_length=200, default="Citizen International Hotel Management College"
    )
    short_name = models.CharField(max_length=50, default="Citizen International")
    tagline = models.CharField(
        max_length=255, default="Shaping Tomorrow's Hospitality Professionals."
    )
    hero_description = models.TextField(
        default="Discover professional hospitality education, practical learning and international qualification pathways at Citizen International Hotel Management College."
    )
    hero_image = models.ImageField(upload_to="site/", blank=True, null=True)
    mobile_hero_image = models.ImageField(upload_to="site/", blank=True, null=True)
    logo = models.ImageField(upload_to="site/", blank=True, null=True)
    address = models.CharField(
        max_length=300,
        default="Citizen International Hotel Management College, Mahendranagar, Bhimdatta-04, Kanchanpur, Nepal, 10400",
    )
    phone = models.CharField(max_length=50, default="984-8745627")
    whatsapp_number = models.CharField(
        max_length=30,
        default="9779848745627",
        help_text="International format without + or spaces",
    )
    email = models.EmailField(default="citizenmnr1@gmail.com")
    opening_hours = models.CharField(
        max_length=200,
        default="Sunday – Friday: 7:00 AM – 4:00 PM (Verify hours in CMS)",
    )
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    tiktok_url = models.URLField(blank=True)
    google_map_embed = models.TextField(
        blank=True,
        help_text="Paste Google Maps iframe embed URL or HTML snippet",
    )
    meta_title = models.CharField(
        max_length=200,
        default="Citizen International Hotel Management College | Mahendranagar, Nepal",
    )
    meta_description = models.TextField(
        default="Professional hospitality education, practical training, and international qualification pathways in Mahendranagar, Nepal."
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Website Settings"
        verbose_name_plural = "Website Settings"

    def __str__(self):
        return self.site_name

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class PageContent(models.Model):
    PAGE_CHOICES = [
        ("about", "About Us"),
        ("practical", "Practical Training"),
        ("admissions", "Admissions"),
        ("career", "Career & Internship"),
        ("student_life", "Student Life"),
        ("privacy", "Privacy Policy"),
        ("terms", "Terms & Conditions"),
    ]
    slug = models.CharField(max_length=50, choices=PAGE_CHOICES, unique=True)
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    content = models.TextField(help_text="Supports basic HTML or plain paragraphs")
    hero_image = models.ImageField(upload_to="pages/", blank=True, null=True)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    is_published = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Website Page"
        verbose_name_plural = "Website Pages"

    def __str__(self):
        return self.title


class Facility(models.Model):
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=100, default="Campus Facility")
    short_description = models.TextField()
    image = models.ImageField(upload_to="facilities/", blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    is_verified = models.BooleanField(
        default=False,
        help_text="Mark verified once confirmed by the college",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Facilities"

    def __str__(self):
        return self.name


class PracticalTraining(models.Model):
    title = models.CharField(max_length=200)
    area = models.CharField(
        max_length=100,
        help_text="e.g., Culinary Arts, Front Office, F&B Service",
    )
    description = models.TextField()
    image = models.ImageField(upload_to="training/", blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Practical Training"
        verbose_name_plural = "Practical Training Areas"

    def __str__(self):
        return self.title


class Testimonial(models.Model):
    author_name = models.CharField(max_length=150)
    role_or_batch = models.CharField(max_length=150, blank=True)
    quote = models.TextField()
    photo = models.ImageField(upload_to="testimonials/", blank=True, null=True)
    is_verified = models.BooleanField(
        default=False,
        help_text="Only publish real, verified student testimonials",
    )
    is_published = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]

    def __str__(self):
        return f"{self.author_name} ({'Verified' if self.is_verified else 'Draft'})"


class ContactMessage(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("read", "Read"),
        ("replied", "Replied"),
        ("archived", "Archived"),
    ]
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} — {self.subject}"


class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255)
    target = models.CharField(max_length=255, blank=True)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Admin Activity Log"
        verbose_name_plural = "Admin Activity Logs"

    def __str__(self):
        return f"{self.action} ({self.created_at:%Y-%m-%d %H:%M})"
