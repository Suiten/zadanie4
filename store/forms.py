from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Rental

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=False)
    last_name = forms.CharField(max_length=150, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email', 'first_name', 'last_name')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = "Имя пользователя"
        self.fields['email'].label = "Электронная почта"
        self.fields['first_name'].label = "Имя"
        self.fields['last_name'].label = "Фамилия"

class RentalForm(forms.Form):
    rental_period_days = forms.ChoiceField(
        choices=Rental.RENTAL_PERIOD_CHOICES,
        label="Срок аренды",
        widget=forms.RadioSelect
    ) 