
from django.core.files.storage import default_storage
from django import forms
from django.core.files.base import ContentFile

from .models import (
    Kitablar,
    Muellifler,
    Janrlar,
    EdebiyyatNovleri,
)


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