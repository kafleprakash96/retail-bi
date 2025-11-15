from django.contrib import admin
from .models import CSVFile


@admin.register(CSVFile)
class CSVFileAdmin(admin.ModelAdmin):
    """
    Admin interface for CSVFile model
    """
    list_display = ('file_name', 'row_count', 'file_size_mb', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('file_name',)
    readonly_fields = ('uploaded_at', 'file_size_mb')
    
    fieldsets = (
        ('File Information', {
            'fields': ('file_name', 'file_path', 's3_url')
        }),
        ('Metadata', {
            'fields': ('columns', 'row_count', 'file_size', 'uploaded_at')
        }),
    )

