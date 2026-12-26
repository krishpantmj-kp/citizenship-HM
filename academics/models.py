from django.db import models
from django.utils.text import slugify
from django.urls import reverse


class Program(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft / Unverified"),
        ("open", "Admission Open"),
        ("closed", "Admission Closed"),
        ("archived", "Archived"),
    ]
    title = models.CharField(max_length=200)
    short_code = models.CharField(max_length=20, blank=True, help_text="e.g., DHM, ADHM")
    slug = models.SlugField(unique=True, blank=True)
    category = models.CharField(max_length=100, default="Hospitality Management")
    short_description = models.TextField()
    full_description = models.TextField(blank=True)
    duration = models.CharField(max_length=100, blank=True, help_text="Verify with college")
    eligibility = models.TextField(blank=True, help_text="Verify with college")
    learning_outcomes = models.TextField(blank=True)
    practical_training_info = models.TextField(blank=True)
    qualification_info = models.TextField(
        blank=True,
        help_text="Verified relationship with awarding/quality assurance body",
    )
    career_pathways_info = models.TextField(blank=True)
    fees_info = models.CharField(
        max_length=200,
        blank=True,
        help_text="Leave blank or note pending until verified by college",
    )
    image = models.ImageField(upload_to="programs/", blank=True, null=True)
    prospectus_pdf = models.FileField(upload_to="prospectus/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    is_featured = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Academic Program"
        verbose_name_plural = "Academic Programs"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("program_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.title


class CourseModule(models.Model):
    program = models.ForeignKey(
        Program, on_delete=models.CASCADE, related_name="modules"
    )
    semester_or_level = models.CharField(max_length=100, default="Semester 1")
    code = models.CharField(max_length=30, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "semester_or_level", "title"]
        verbose_name = "Course Module"
        verbose_name_plural = "Course Curriculum"

    def __str__(self):
        return f"{self.program.short_code or self.program.title} — {self.title}"


class Faculty(models.Model):
    name = models.CharField(max_length=150)
    designation = models.CharField(max_length=150)
    department = models.CharField(max_length=150, blank=True)
    qualifications = models.CharField(max_length=255, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="faculty/", blank=True, null=True)
    email = models.EmailField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Faculty"

    def __str__(self):
        return f"{self.name} — {self.designation}"


class CareerPathway(models.Model):
    title = models.CharField(max_length=200)
    sector = models.CharField(max_length=150, default="Hospitality & Tourism")
    description = models.TextField()
    icon = models.CharField(max_length=50, default="work")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Career & Internship Pathway"
        verbose_name_plural = "Career & Internship Pathways"

    def __str__(self):
        return self.title
