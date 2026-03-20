from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, Permission
from produition.models import CustomUser

class UserAdminCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ("email", "username", "phone")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

class UserPermissionsForm(forms.ModelForm):
    # We can simplify "Access to pages" by mapping groups to "Sections"
    # Or just use the standard many-to-many field with a better widget
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Groupes de permissions (Accès aux pages)"
    )

    class Meta:
        model = CustomUser
        fields = ("groups", "is_staff", "is_superuser")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not Group.objects.exists():
            # Create default groups if they don't exist
            Group.objects.get_or_create(name="Gestionnaire de Messages")
            Group.objects.get_or_create(name="Gestionnaire de Vidéos")
            Group.objects.get_or_create(name="Gestionnaire de Portfolio")
            Group.objects.get_or_create(name="Gestionnaire de Partenaires")
            # Refresh queryset
            self.fields['groups'].queryset = Group.objects.all()
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ("first_name", "last_name", "email", "phone")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
