from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Q
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.timezone import now
from datetime import timedelta
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa

from .models import Note, ContactMessage, User
from .forms import ContactForm

# ---------------- AUTH VIEWS -----------------
def register_page(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.warning(request, "Passwords do not match.")
            return redirect("register_page")

        if User.objects.filter(username=username).exists():
            messages.warning(request, "Username already exists.")
            return redirect("register_page")

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, "Account created successfully. Please login.")
        return redirect("login_page")

    return render(request, "auth/register_page.html")


def login_page(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            messages.success(request, f"Welcome, {user.username}!")
            return redirect("home_page")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "auth/login_page.html")


def logout_page(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("login_page")


# ---------------- WEB PAGES -----------------
def home_page(request):
    return render(request, 'website/index.html')


def contact_page(request):
    success = False

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            if request.user.is_authenticated:
                contact.user = request.user

            contact.save()
            success = True
            messages.success(request, "Message sent successfully!")
            form = ContactForm()
    else:
        form = ContactForm()

    return render(request, 'website/contact.html', {
        'form': form,
        'success': success
    })



def about_page(request):
    return render(request, 'website/about.html')


# ---------------- NOTES VIEWS -----------------


def notes_page(request):
    if not request.user.is_authenticated:
        messages.warning(request, "Please login first to view notes.")
        return redirect("login_page")

    query = request.GET.get('q', '')
    if query:
        notes = Note.objects.filter(
            Q(user=request.user) &
            (Q(title__icontains=query) | Q(description__icontains=query))
        )
    else:
        notes = Note.objects.filter(user=request.user)

    return render(request, "notes/view_notes.html", {"notes": notes, "query": query})


def note_detail(request, id):
    if not request.user.is_authenticated:
        messages.warning(request, "Please login first.")
        return redirect("login_page")

    note = get_object_or_404(Note, id=id, user=request.user)
    return render(request, "notes/note_detail.html", {"note": note})


def add_note(request):
    if not request.user.is_authenticated:
        messages.warning(request, "Please login first.")
        return redirect("login_page")

    if request.method == 'POST':
        Note.objects.create(
            user=request.user,
            title=request.POST.get("title"),
            description=request.POST.get("description"),
            image=request.FILES.get("image")
        )
        messages.success(request, "Note added successfully!")
        return redirect("notes_page")

    return render(request, "notes/add_note.html")


def update_note(request, id):
    if not request.user.is_authenticated:
        messages.warning(request, "Please login first.")
        return redirect("login_page")

    note = get_object_or_404(Note, id=id, user=request.user)

    if request.method == "POST":
        note.title = request.POST.get("title")
        note.description = request.POST.get("description")
        if request.FILES.get("image"):
            note.image = request.FILES.get("image")
        note.save()
        messages.success(request, "Note updated successfully!")
        return redirect("notes_page")

    return render(request, "notes/update_note.html", {"note": note})


def delete_note(request, id):
    if not request.user.is_authenticated:
        messages.warning(request, "Please login first.")
        return redirect("login_page")

    note = get_object_or_404(Note, id=id, user=request.user)
    note.delete()
    messages.success(request, "Note deleted successfully!")
    return redirect("notes_page")



# ================= ADMIN DASHBOARD =================
@staff_member_required
def admin_dashboard(request):
    last_7_days = now() - timedelta(days=7)

    context = {
        "total_users": User.objects.count(),
        "total_notes": Note.objects.count(),
        "today_notes": Note.objects.filter(created_at__date=now().date()).count(),
        "weekly_notes": Note.objects.filter(created_at__gte=last_7_days).count(),

        "total_contacts": ContactMessage.objects.count(),
        "today_contacts": ContactMessage.objects.filter(created_at__date=now().date()).count(),
        "weekly_contacts": ContactMessage.objects.filter(created_at__gte=last_7_days).count(),
        "monthly_contacts": ContactMessage.objects.filter(
            created_at__month=now().month,
            created_at__year=now().year
        ).count(),
    }

    return render(request, "admin/dashboard.html", context)


# ================= NOTES REPORT =================
@staff_member_required
def notes_report(request):
    notes = Note.objects.select_related('user').all().order_by('-created_at')
    users = User.objects.all()

    # Filters
    start = request.GET.get('start')
    end = request.GET.get('end')
    user_id = request.GET.get('user')

    if start:
        notes = notes.filter(created_at__date__gte=start)

    if end:
        notes = notes.filter(created_at__date__lte=end)

    if user_id:
        notes = notes.filter(user_id=user_id)

    context = {
        "notes": notes,
        "users": users
    }

    return render(request, "admin/reports.html", context)


# ================= NOTES REPORT PDF =================
@staff_member_required
def notes_report_pdf(request):
    notes = Note.objects.select_related('user').all()

    # Same filters as report page
    start = request.GET.get('start')
    end = request.GET.get('end')
    user_id = request.GET.get('user')

    if start:
        notes = notes.filter(created_at__date__gte=start)

    if end:
        notes = notes.filter(created_at__date__lte=end)

    if user_id:
        notes = notes.filter(user_id=user_id)

    template = get_template("admin/report_pdf.html")
    html = template.render({"notes": notes})

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="notes_report.pdf"'

    pisa.CreatePDF(html, dest=response)
    return response


# ================= CONTACT REPORT =================


@staff_member_required
def contact_reports(request):
    contacts = ContactMessage.objects.all().order_by('-created_at')
    users = User.objects.all()

    # Filters
    start = request.GET.get('start')
    end = request.GET.get('end')
    user_filter = request.GET.get('user')

    if start:
        contacts = contacts.filter(created_at__date__gte=start)
    if end:
        contacts = contacts.filter(created_at__date__lte=end)

    if user_filter:
        if user_filter == "guest":
            contacts = contacts.filter(user__isnull=True)
        else:
            try:
                contacts = contacts.filter(user_id=int(user_filter))
            except ValueError:
                contacts = contacts.none()
    else:
        contacts = contacts.filter(user__isnull=False)

    return render(request, "admin/contact_reports.html", {
        "contacts": contacts,
        "users": users
    })


# ================= CONTACT REPORT PDF =================
@staff_member_required
def contact_report_pdf(request):
    contacts = ContactMessage.objects.all().order_by('-created_at')

    # Filters
    start = request.GET.get('start')
    end = request.GET.get('end')
    user_filter = request.GET.get('user')

    if start:
        contacts = contacts.filter(created_at__date__gte=start)
    if end:
        contacts = contacts.filter(created_at__date__lte=end)

    if user_filter:
        if user_filter == "guest":
            contacts = contacts.filter(user__isnull=True)
        else:
            try:
                contacts = contacts.filter(user_id=int(user_filter))
            except ValueError:
                contacts = contacts.none()
    else:
        
        contacts = contacts.filter(user__isnull=False)

    template = get_template('admin/contact_reports_pdf.html')
    context = {'contacts': contacts}
    html = template.render(context)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="contact_report.pdf"'
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response
