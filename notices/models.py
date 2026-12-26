from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from django.urls import reverse
from academics.models import Program


class Notice(models.Model):
    CATEGORY_CHOICES = [
        ("admission", "Admission"),
        ("examination", "Examination"),
        ("academic", "Academic"),
        ("events", "Events"),
        ("general", "General"),
        ("urgent", "Urgent"),
    ]
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("scheduled", "Scheduled"),
        ("published", "Published"),
        ("archived", "Archived"),
    ]
    PRIORITY_CHOICES = [
        ("normal", "Normal"),
        ("important", "Important"),
        ("urgent", "Urgent"),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True, max_length=255)
    short_description = models.TextField(
        help_text="Shown in notice cards and Web Push notification body"
    )
    content = models.TextField()
    category = models.CharField(
        max_length=30, choices=CATEGORY_CHOICES, default="general"
    )
    priority = models.CharField(
        max_length=20, choices=PRIORITY_CHOICES, default="normal"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    featured_image = models.ImageField(upload_to="notices/", blank=True, null=True)
    pdf_attachment = models.FileField(upload_to="notices/pdfs/", blank=True, null=True)
    published_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(blank=True, null=True)
    is_pinned = models.BooleanField(default=False)

    # Automatic Web Push control
    send_push_notification = models.BooleanField(
        default=True,
        help_text="Automatically send Web Push notification to subscribed students when published",
    )
    push_sent_at = models.DateTimeField(
        blank=True,
        null=True,
        editable=False,
        help_text="Timestamp when automatic push was dispatched (prevents duplicate sends)",
    )

    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_pinned", "-published_at"]
        verbose_name = "Notice"
        verbose_name_plural = "News & Notices"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:220] or "notice"
            slug = base
            counter = 1
            while Notice.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("notice_detail", kwargs={"slug": self.slug})

    @property
    def is_live(self):
        now = timezone.now()
        if self.status != "published":
            return False
        if self.published_at > now:
            return False
        if self.expires_at and self.expires_at < now:
            return False
        return True

    def __str__(self):
        return self.title


class Event(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    event_date = models.DateTimeField()
    location = models.CharField(max_length=200, default="College Campus, Mahendranagar")
    image = models.ImageField(upload_to="events/", blank=True, null=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-event_date"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class GalleryAlbum(models.Model):
    CATEGORY_CHOICES = [
        ("campus", "Campus"),
        ("culinary", "Culinary Arts"),
        ("practical", "Practical Training"),
        ("events", "Events"),
        ("student_life", "Student Activities"),
        ("graduation", "Graduation"),
        ("industry", "Industry Visits"),
    ]
    title = models.CharField(max_length=200)
    category = models.CharField(
        max_length=30, choices=CATEGORY_CHOICES, default="campus"
    )
    description = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to="gallery/covers/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    album = models.ForeignKey(
        GalleryAlbum, on_delete=models.CASCADE, related_name="images"
    )
    title = models.CharField(max_length=200, blank=True)
    caption = models.TextField(blank=True)
    image = models.ImageField(upload_to="gallery/images/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.title or f"Photo in {self.album.title}"


class VideoItem(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    video_url = models.URLField(help_text="YouTube or Vimeo URL")
    thumbnail = models.ImageField(upload_to="gallery/videos/", blank=True, null=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class AdmissionInquiry(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("enrolled", "Enrolled"),
        ("closed", "Closed"),
    ]
    student_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=30)
    email = models.EmailField()
    interested_program = models.ForeignKey(
        Program, on_delete=models.SET_NULL, null=True, blank=True
    )
    previous_education = models.CharField(max_length=200, blank=True)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Admission Inquiry"
        verbose_name_plural = "Admission Inquiries"

    def __str__(self):
        return f"{self.student_name} — {self.phone}"
