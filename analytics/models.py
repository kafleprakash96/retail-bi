from django.db import models
from django.utils import timezone


class CSVFile(models.Model):
    """
    Model to store metadata about uploaded CSV files.
    The actual data is processed using pandas and kept in memory,
    not stored row-by-row in the database.
    """
    file_name = models.CharField(max_length=255)
    file_path = models.FileField(upload_to='uploads/', blank=True, null=True)
    s3_url = models.URLField(max_length=500, blank=True, null=True)  # For Phase 2
    uploaded_at = models.DateTimeField(default=timezone.now)
    columns = models.JSONField(blank=True, null=True)  # Store list of column names
    row_count = models.IntegerField(default=0)
    file_size = models.BigIntegerField(help_text="File size in bytes")
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'CSV File'
        verbose_name_plural = 'CSV Files'
    
    def __str__(self):
        return f"{self.file_name} - {self.uploaded_at.strftime('%Y-%m-%d %H:%M')}"
    
    @property
    def file_size_mb(self):
        """Return file size in MB"""
        return round(self.file_size / (1024 * 1024), 2)

