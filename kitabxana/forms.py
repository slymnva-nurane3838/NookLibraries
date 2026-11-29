from django.core.files.storage import default_storage
from django.contrib.auth.models import User
from django import forms

from .models import (
    Kitablar,
    Muellifler,
    Janrlar,
)


class MuellifForm(forms.ModelForm):

    class Meta:
        model = Muellifler
        fields = [
            'ad_soyad',
            'dogum_tarixi',
            'olke',
            'haqqinda',
        ]

    haqqinda = forms.CharField(
    label='Haqqında',
    widget=forms.Textarea(attrs={
        'rows': 5,
        'placeholder': 'Müəllif haqqında məlumat yazın...'
    }),
    required=False
)


class JanrForm(forms.ModelForm):

    tesvir = forms.CharField(
        label='Təsvir',
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Janr haqqında məlumat yazın...'
        }),
        required=False
    )

    class Meta:
        model = Janrlar
        fields = [
            'janr_adi',
            'tesvir',
        ]


class KitabForm(forms.ModelForm):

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
            'janr',
            'tesvir',
            'sehife_sayi',
        ]

        widgets = {
            'tesvir': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': 'Kitab haqqında məlumatı daxil edin...'
            }),
        }

        
    def save(self, commit=True):

        instance = super().save(commit=False)

        sekil = self.cleaned_data.get('uz_qabi_sekil')
        pdf = self.cleaned_data.get('pdf_yukle')

        if sekil:
            fayl_yolu = default_storage.save(
                f'kitab_uz_qabi/{sekil.name}',
                sekil
            )

            instance.uz_qabi = fayl_yolu

        if pdf:
            pdf_yolu = default_storage.save(
                f'kitab_pdf/{pdf.name}',
                pdf
            )

            instance.pdf_fayl = pdf_yolu

        if commit:
            instance.save()

        return instance
