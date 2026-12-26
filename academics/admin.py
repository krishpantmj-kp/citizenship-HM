from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline
from .models import Program, CourseModule, Faculty, CareerPathway


class CourseModuleInline(TabularInline):
    model = CourseModule
    extra = 1
    fields = ("semester_or_level", "code", "title", "order")


@admin.register(Program)
class ProgramAdmin(ModelAdmin):
    list_display = ("title", "short_code", "category", "status", "is_featured", "is_verified", "order")
    list_filter = ("status", "category", "is_featured", "is_verified")
    list_editable = ("status", "is_featured", "is_verified", "order")
    search_fields = ("title", "short_code", "short_description")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [CourseModuleInline]
    fieldsets = (
        ("Basic Information", {"fields": ("title", "short_code", "slug", "category", "short_description", "full_description", "image")}),
        ("Academic Details", {"fields": ("duration", "eligibility", "learning_outcomes", "practical_training_info", "qualification_info", "career_pathways_info", "fees_info", "prospectus_pdf")}),
        ("Publishing & Verification", {"fields": ("status", "is_featured", "is_verified", "order")}),
        ("SEO", {"fields": ("meta_title", "meta_description")}),
    )


@admin.register(CourseModule)
class CourseModuleAdmin(ModelAdmin):
    list_display = ("title", "program", "semester_or_level", "code", "order")
    list_filter = ("program", "semester_or_level")
    search_fields = ("title", "code", "description")


@admin.register(Faculty)
class FacultyAdmin(ModelAdmin):
    list_display = ("name", "designation", "department", "is_verified", "is_active", "order")
    list_filter = ("department", "is_verified", "is_active")
    list_editable = ("is_verified", "is_active", "order")
    search_fields = ("name", "designation", "qualifications")


@admin.register(CareerPathway)
class CareerPathwayAdmin(ModelAdmin):
    list_display = ("title", "sector", "is_active", "order")
    list_filter = ("sector", "is_active")
    list_editable = ("is_active", "order")
    search_fields = ("title", "description")
