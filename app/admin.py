from django.contrib import admin
from .models import Note, ContactMessage


# -------- NOTES MODEL ----------
@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'created_at')
    search_fields = ('title', 'description', 'user__username')
    list_filter = ('created_at', 'user')
    ordering = ('-created_at',)


# -------- CONTACT MESSAGE ----------
@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email',  'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'email',  'message')