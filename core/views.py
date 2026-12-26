from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.utils import timezone

from academics.models import Program, Faculty, CareerPathway
from notices.models import Notice, Event, GalleryAlbum, GalleryImage, VideoItem
from .models import PageContent, Facility, PracticalTraining, Testimonial
from .forms import AdmissionInquiryForm, ContactMessageForm


def home(request):
    programs = Program.objects.filter(is_featured=True).exclude(status="archived")[:6]
    facilities = Facility.objects.filter(is_active=True)[:6]
    training_areas = PracticalTraining.objects.filter(is_active=True)[:6]
    faculty_list = Faculty.objects.filter(is_active=True)[:4]
    career_pathways = CareerPathway.objects.filter(is_active=True)[:6]
    testimonials = Testimonial.objects.filter(is_published=True, is_verified=True)[:6]
    gallery_images = GalleryImage.objects.select_related("album").all()[:10]
    latest_notices = Notice.objects.filter(
        status="published", published_at__lte=timezone.now()
    )[:4]
    return render(
        request,
        "core/home.html",
        {
            "programs": programs,
            "facilities": facilities,
            "training_areas": training_areas,
            "faculty_list": faculty_list,
            "career_pathways": career_pathways,
            "testimonials": testimonials,
            "gallery_images": gallery_images,
            "latest_notices": latest_notices,
        },
    )


def about(request):
    page = PageContent.objects.filter(slug="about").first()
    faculty_list = Faculty.objects.filter(is_active=True)[:8]
    return render(request, "core/about.html", {"page": page, "faculty_list": faculty_list})


def academics_view(request):
    programs = Program.objects.exclude(status="archived")
    return render(request, "academics/program_list.html", {"programs": programs})


def program_detail(request, slug):
    program = get_object_or_404(Program, slug=slug)
    modules = program.modules.all()
    other_programs = Program.objects.exclude(pk=program.pk).exclude(status="archived")[:3]
    return render(
        request,
        "academics/program_detail.html",
        {
            "program": program,
            "modules": modules,
            "other_programs": other_programs,
        },
    )


def practical_training(request):
    page = PageContent.objects.filter(slug="practical").first()
    training_areas = PracticalTraining.objects.filter(is_active=True)
    return render(
        request,
        "core/practical_training.html",
        {"page": page, "training_areas": training_areas},
    )


def facilities_view(request):
    facilities = Facility.objects.filter(is_active=True)
    return render(request, "core/facilities.html", {"facilities": facilities})


def admissions_view(request):
    page = PageContent.objects.filter(slug="admissions").first()
    programs = Program.objects.exclude(status="archived")
    if request.method == "POST":
        form = AdmissionInquiryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Thank you! Your admission inquiry has been received. Our admissions team will contact you soon.",
            )
            return redirect("admissions")
    else:
        program_id = request.GET.get("program")
        initial = {"interested_program": program_id} if program_id else {}
        form = AdmissionInquiryForm(initial=initial)
    return render(
        request,
        "core/admissions.html",
        {"page": page, "programs": programs, "form": form},
    )


def career_view(request):
    page = PageContent.objects.filter(slug="career").first()
    pathways = CareerPathway.objects.filter(is_active=True)
    return render(
        request,
        "core/career.html",
        {"page": page, "pathways": pathways},
    )


def student_life(request):
    page = PageContent.objects.filter(slug="student_life").first()
    events = Event.objects.filter(is_published=True)[:6]
    gallery_images = GalleryImage.objects.select_related("album").all()[:8]
    return render(
        request,
        "core/student_life.html",
        {"page": page, "events": events, "gallery_images": gallery_images},
    )


def gallery_view(request):
    category = request.GET.get("category", "")
    albums = GalleryAlbum.objects.prefetch_related("images").all()
    if category:
        albums = albums.filter(category=category)
    images = GalleryImage.objects.select_related("album").all()
    if category:
        images = images.filter(album__category=category)
    videos = VideoItem.objects.filter(is_published=True)
    return render(
        request,
        "notices/gallery.html",
        {
            "albums": albums,
            "images": images,
            "videos": videos,
            "categories": GalleryAlbum.CATEGORY_CHOICES,
            "active_category": category,
        },
    )


def notice_list(request):
    category = request.GET.get("category", "")
    query = request.GET.get("q", "").strip()
    notices_qs = Notice.objects.filter(
        status="published", published_at__lte=timezone.now()
    )
    if category:
        notices_qs = notices_qs.filter(category=category)
    if query:
        notices_qs = notices_qs.filter(
            Q(title__icontains=query)
            | Q(short_description__icontains=query)
            | Q(content__icontains=query)
        )
    paginator = Paginator(notices_qs, 9)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "notices/notice_list.html",
        {
            "page_obj": page_obj,
            "categories": Notice.CATEGORY_CHOICES,
            "active_category": category,
            "query": query,
        },
    )


def notice_detail(request, slug):
    notice = get_object_or_404(Notice, slug=slug, status="published")
    recent_notices = (
        Notice.objects.filter(status="published", published_at__lte=timezone.now())
        .exclude(pk=notice.pk)[:4]
    )
    return render(
        request,
        "notices/notice_detail.html",
        {"notice": notice, "recent_notices": recent_notices},
    )


def events_view(request):
    events = Event.objects.filter(is_published=True)
    return render(request, "notices/events.html", {"events": events})


def faculty_view(request):
    faculty_list = Faculty.objects.filter(is_active=True)
    return render(request, "academics/faculty.html", {"faculty_list": faculty_list})


def contact_view(request):
    if request.method == "POST":
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Thank you for contacting Citizen International. We have received your message.",
            )
            return redirect("contact")
    else:
        form = ContactMessageForm()
    return render(request, "core/contact.html", {"form": form})


def static_page(request, slug, default_title):
    page = PageContent.objects.filter(slug=slug).first()
    return render(
        request,
        "core/static_page.html",
        {"page": page, "default_title": default_title},
    )


def offline_view(request):
    return render(request, "core/offline.html")


def robots_txt(request):
    content = "User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: /sitemap.xml\n"
    return HttpResponse(content, content_type="text/plain")


def service_worker(request):
    from django.conf import settings
    sw_path = settings.BASE_DIR / "static" / "js" / "sw.js"
    return HttpResponse(sw_path.read_text(encoding="utf-8"), content_type="application/javascript")


def manifest_webmanifest(request):
    from django.conf import settings
    path = settings.BASE_DIR / "static" / "manifest.webmanifest"
    return HttpResponse(path.read_text(encoding="utf-8"), content_type="application/manifest+json")
