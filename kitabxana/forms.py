
from django.core.files.storage import default_storage
from django import forms
from django.core.files.base import ContentFile
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth import get_user_model

from .models import (
    Kitablar,
    Muellifler,
    Janrlar,
    EdebiyyatNovleri,
)


User = get_user_model()


class MuellifForm(forms.ModelForm):

    ad_soyad = forms.CharField(
        label='Ad və soyad',
        max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'Müəllifin adını və soyadını daxil edin'
        })
    )

    olke = forms.CharField(
        label='Ölkə',
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Müəllifin ölkəsini daxil edin'
        })
    )

    haqqinda = forms.CharField(
        label='Haqqında',
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 5,
            'placeholder': 'Müəllif haqqında məlumat yazın...'
        })
    )

    class Meta:
        model = Muellifler
        fields = [
            'ad_soyad',
            'olke',
            'haqqinda',
        ]


class JanrForm(forms.ModelForm):

    janr_adi = forms.CharField(
        label='Janrın adı',
        widget=forms.TextInput(attrs={
            'placeholder': 'Janrın adını daxil edin'
        })
    )

    tesvir = forms.CharField(
        label='Təsvir',
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Janr haqqında məlumat yazın...'
        })
    )

    class Meta:
        model = Janrlar
        fields = [
            'janr_adi',
            'tesvir',
        ]


class KitabForm(forms.ModelForm):

    kitab_adi = forms.CharField(
        label='Kitabın adı',
        widget=forms.TextInput(attrs={
            'placeholder': 'Kitabın adını daxil edin'
        })
    )

    muellif = forms.ModelChoiceField(
        queryset=Muellifler.objects.all(),
        label='Müəllif',
        empty_label='Müəllif seçin'
    )

    edebiyyat_novu = forms.ModelChoiceField(
        queryset=EdebiyyatNovleri.objects.all(),
        label='Ədəbiyyat növü',
        empty_label='Ədəbiyyat növü seçin'
    )

    janr = forms.ModelChoiceField(
        queryset=Janrlar.objects.all(),
        label='Janr',
        empty_label='Janr seçin'
    )

    kitab_dili = forms.ChoiceField(
        choices=[('', 'Kitabın dilini seçin')] + list(
            Kitablar._meta.get_field('kitab_dili').choices
        ),
        label='Kitabın dili',
        required=False
    )

    tesvir = forms.CharField(
        label='Kitab haqqında',
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 6,
            'placeholder': 'Kitab haqqında məlumatı daxil edin...'
        })
    )

    uz_qabi_sekil = forms.ImageField(
        label='Kitabın üz qabığı',
        required=False
    )

    pdf_yukle = forms.FileField(
        label='Kitabın PDF faylı',
        required=False
    )

    sehife_sayi = forms.IntegerField(
        label='Səhifə sayı',
        required=False,
        min_value=1,
        widget=forms.NumberInput(attrs={
            'placeholder': 'Məsələn: 250'
        })
    )

    class Meta:
        model = Kitablar
        fields = [
            'kitab_adi',
            'muellif',
            'edebiyyat_novu',
            'janr',
            'kitab_dili',
            'sehife_sayi',
            'tesvir',
            'uz_qabi_sekil',
            'pdf_yukle',
        ]

    def save(self, commit=True):
        instance = super().save(commit=False)

        sekil = self.cleaned_data.get('uz_qabi_sekil')
        pdf = self.cleaned_data.get('pdf_yukle')

        if sekil:
            sekil_content = ContentFile(
                b''.join(sekil.chunks())
            )

            fayl_yolu = default_storage.save(
                f'kitab_uz_qabi/{sekil.name}',
                sekil_content
            )

            instance.uz_qabi = fayl_yolu

        if pdf:
            pdf_content = ContentFile(
                b''.join(pdf.chunks())
            )

            pdf_yolu = default_storage.save(
                f'kitab_pdf/{pdf.name}',
                pdf_content
            )

            instance.pdf_fayl = pdf_yolu

        if commit:
            instance.save()

        return instance


class QeydiyyatForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        label='E-poçt ünvanı',
        widget=forms.EmailInput(attrs={
            'placeholder': 'E-poçt ünvanınızı daxil edin'
        })
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')

    def clean_email(self):
        email = self.cleaned_data.get('email')

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'Bu e-poçt ünvanı artıq istifadə olunur.'
            )

        return email


class ProfilMelumatlariForm(forms.ModelForm):

    username = forms.CharField(
        label='İstifadəçi adı',
        max_length=150,
        widget=forms.TextInput(attrs={
            'placeholder': 'Yeni istifadəçi adınızı daxil edin'
        })
    )

    email = forms.EmailField(
        label='E-poçt ünvanı',
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Yeni e-poçt ünvanınızı daxil edin'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean_username(self):
        username = self.cleaned_data['username']

        if User.objects.exclude(
            pk=self.instance.pk
        ).filter(username__iexact=username).exists():
            raise forms.ValidationError(
                'Bu istifadəçi adı artıq istifadə olunur.'
            )

        return username

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.exclude(
            pk=self.instance.pk
        ).filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'Bu e-poçt ünvanı artıq istifadə olunur.'
            )

        return email


class ProfilSifreDeyisForm(PasswordChangeForm):

    old_password = forms.CharField(
        label='Hazırkı şifrə',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Hazırkı şifrənizi daxil edin'
        })
    )

    new_password1 = forms.CharField(
        label='Yeni şifrə',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Yeni şifrənizi daxil edin'
        })
    )

    new_password2 = forms.CharField(
        label='Yeni şifrənin təkrarı',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Yeni şifrənizi yenidən daxil edin'
        })
    )
