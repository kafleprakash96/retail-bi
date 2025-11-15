from django import forms
from .models import CSVFile


class CSVUploadForm(forms.ModelForm):
    """
    Form for uploading CSV files.
    Only accepts CSV files through validation.
    """
    class Meta:
        model = CSVFile
        fields = ['file_path']
        widgets = {
            'file_path': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.csv'
            })
        }
        labels = {
            'file_path': 'Choose CSV File'
        }
    
    def clean_file_path(self):
        file = self.cleaned_data.get('file_path')
        if file:
            if not file.name.endswith('.csv'):
                raise forms.ValidationError('Only CSV files are allowed.')
            # Check file size (limit to 50MB)
            if file.size > 50 * 1024 * 1024:
                raise forms.ValidationError('File size must be under 50MB.')
        return file
