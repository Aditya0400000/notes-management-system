from django.urls import path
from .views import *

urlpatterns = [

    # ---------------- AUTH -----------------
    path('login/', login_page, name="login_page"),
    path('logout/', logout_page, name="logout_page"),
    path('register/', register_page, name="register_page"),

    # ---------------- WEB PAGES -----------------
    path('', home_page, name="home_page"),
    path('contact/', contact_page, name="contact_page"),
    path('about/', about_page, name="about_page"),

    # ---------------- NOTES -----------------
    path('notes/', notes_page, name="notes_page"),
    path('notes/add/', add_note, name="add_note"),
    path('notes/<int:id>/', note_detail, name="note_detail"),
    path('notes/edit/<int:id>/', update_note, name="update_note"),
    path('notes/delete/<int:id>/', delete_note, name="delete_note"),

    # ---------------- ADMIN -----------------
    path('dashboard/', admin_dashboard, name='admin_dashboard'),
    path('reports/', notes_report, name='notes_report'),
    path('reports/pdf/', notes_report_pdf, name='notes_report_pdf'),
    path('contacts/', contact_reports, name='contact_reports'),
    path('contacts/pdf/', contact_report_pdf, name='contact_report_pdf'),


]
