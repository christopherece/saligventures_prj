from django.contrib import admin

from .models import Document, Folder

class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'uploaded_at')
    list_filter = ('user', 'uploaded_at')
    search_fields = ('title', 'description')

admin.site.register(Document, DocumentAdmin)
admin.site.register(Folder)
