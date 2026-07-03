from django import forms
from django.utils import timezone
from .models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'details', 'total_target', 'end_time', 'cover_image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'input input-bordered w-full rounded-lg', 'placeholder': 'Project title'}),
            'details': forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full rounded-lg', 'rows': 5, 'placeholder': 'Describe your project...'}),
            'total_target': forms.NumberInput(attrs={'class': 'input input-bordered w-full rounded-lg', 'placeholder': '10000'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'input input-bordered w-full rounded-lg'}),
            'cover_image': forms.FileInput(attrs={'class': 'file-input file-input-bordered w-full rounded-lg'}),
        }

    def clean_total_target(self):
        target = self.cleaned_data['total_target']
        if target <= 0:
            raise forms.ValidationError("Target must be greater than zero")
        return target

    def clean_end_time(self):
        end = self.cleaned_data.get('end_time')
        if end and end <= timezone.now():
            raise forms.ValidationError("End time must be in the future")
        return end


class ProjectSearchForm(forms.Form):
    start_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
