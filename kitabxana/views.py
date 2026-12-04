
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import redirect_to_login
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.core.files.storage import default_storage
from django.db.models import Count, Q, F, Avg
from django.core.paginator import Paginator

from django.contrib.auth import (
    login,
    logout,
    authenticate,
    update_session_auth_hash,
)

from .models import (
    DjangoFavoriler,
    DashboardActivity,
    OxuSiyahisi,
    DjangoOxuSiyahisi,
    OxunmusKitablar,
    KitabBaxislar,
    Kitablar,
    Istifadeciler,
    Muellifler,
    Janrlar,
    EdebiyyatNovleri,
    Favoriler,
    Reyler,
    KitabTeklifleri,
    SaytTeklifleri,
    IstifadeciProfili,
)

from .forms import (
    QeydiyyatForm,
    MuellifForm,
    JanrForm,
    KitabForm,
    ProfilMelumatlariForm,
    ProfilSifreDeyisForm,
)


@login_required(login_url='giris')
def favori_deyis(request, kitab_id):
    kitab = get_object_or_404(Kitablar, kitab_id=kitab_id)

    favori = DjangoFavoriler.objects.filter(
        istifadeci=request.user,
        kitab=kitab
    )

    if favori.exists():
        favori.delete()
    else:
        DjangoFavoriler.objects.create(
            istifadeci=request.user,
            kitab=kitab
        )

    return redirect('kitab_detallari', kitab_id=kitab_id)



def kitab_detallari(request, kitab_id):
    kitab = get_object_or_404(
        Kitablar.objects.annotate(
            favori_sayi=Count('djangofavoriler', distinct=True),
            baxis_sayi=Count('kitab_baxislar', distinct=True)
        ),
        kitab_id=kitab_id
    )

    if request.user.is_authenticated:
        KitabBaxislar.objects.get_or_create(
            kitab=kitab,
            istifadeci=request.user
        )
    else:
        if not request.session.session_key:
            request.session.create()

        sessiya_id = request.session.session_key

        if not KitabBaxislar.objects.filter(
            kitab=kitab,
            sessiya_id=sessiya_id
        ).exists():
            KitabBaxislar.objects.create(
                kitab=kitab,
                sessiya_id=sessiya_id
            )

    favoride = False
    istifadecinin_reyi = None
    oxu_siyahisindedir = False
    kitab_oxunub = False

    if request.user.is_authenticated:
        favoride = DjangoFavoriler.objects.filter(
            istifadeci=request.user,
            kitab=kitab
        ).exists()

        istifadecinin_reyi = OxunmusKitablar.objects.filter(
            istifadeci=request.user,
            kitab=kitab
        ).first()

        kitab_oxunub = istifadecinin_reyi is not None

        oxu_siyahisindedir = DjangoOxuSiyahisi.objects.filter(
            istifadeci=request.user,
            kitab=kitab
        ).exists()

    reyler = OxunmusKitablar.objects.filter(
        kitab=kitab,
        qiymet__isnull=False
    ).select_related(
        'istifadeci'
    ).order_by('-oxunma_tarixi')

    orta_qiymet = reyler.aggregate(
        orta=Avg('qiymet')
    )['orta']

    rey_sayi = reyler.count()

    return render(
        request,
        'sehifeler/kitab_detallari.html',
        {
            'kitab': kitab,
            'favoride': favoride,
            'reyler': reyler,
            'orta_qiymet': orta_qiymet,
            'rey_sayi': rey_sayi,
            'istifadecinin_reyi': istifadecinin_reyi,
            'oxu_siyahisindedir': oxu_siyahisindedir,
            'kitab_oxunub': kitab_oxunub,
        }
    )
@login_required(login_url='giris')
@require_POST
def oxuduqlarimdan_cixar(request, kitab_id):
    kitab = get_object_or_404(Kitablar, kitab_id=kitab_id)

    OxunmusKitablar.objects.filter(
        istifadeci=request.user,
        kitab=kitab
    ).delete()

    messages.success(request, 'Kitab Oxuduqlarım bölməsindən çıxarıldı!')

    return redirect('kitab_detallari', kitab_id=kitab_id)



def kitab_redakte(request, kitab_id):
    kitab = get_object_or_404(Kitablar, kitab_id=kitab_id)

    if request.method == 'POST':
        form = KitabForm(request.POST, request.FILES, instance=kitab)

        if form.is_valid():
            form.save()
            messages.success(request, 'Dəyişikliklər uğurla yadda saxlanıldı!')
            return redirect('kitab_redakte', kitab_id=kitab_id)

    else:
        form = KitabForm(instance=kitab)

    return render(
        request,
        'sehifeler/kitab_redakte.html',
        {
            'form': form,
            'kitab': kitab
        }
    )


@login_required
@require_POST
def kitab_pdf_sil(request, kitab_id):
    kitab = get_object_or_404(Kitablar, kitab_id=kitab_id)

    if kitab.pdf_fayl:
        fayl_yolu = kitab.pdf_fayl

        if default_storage.exists(fayl_yolu):
            default_storage.delete(fayl_yolu)

        kitab.pdf_fayl = ''
        kitab.save()

        messages.success(request, 'PDF faylı uğurla silindi.')

    return redirect('kitab_redakte', kitab_id=kitab_id)


@user_passes_test(lambda u: u.is_staff)
def kitab_sil(request, kitab_id):
    kitab = get_object_or_404(Kitablar, kitab_id=kitab_id)

    if request.method == 'POST':
        kitab_adi = kitab.kitab_adi
        kitab.delete()

        messages.success(
            request,
            f'"{kitab_adi}" kitabı uğurla silindi!'
        )

        return redirect('dashboard')

    return render(
        request,
        'sehifeler/kitab_sil.html',
        {'kitab': kitab}
    )

def ana_sehife(request):
    kitablar = Kitablar.objects.annotate(
        favori_sayi=Count('djangofavoriler', distinct=True),
        baxis_sayi=Count('kitab_baxislar', distinct=True),
        orta_qiymet=Avg('oxunmus_kitablar__qiymet')
    )

    populyar_kitablar = kitablar.order_by(
        '-baxis_sayi',
        '-elave_tarixi'
    )[:4]

    son_kitablar = kitablar.order_by(
        '-elave_tarixi',
        '-kitab_id'
    )[:4]

    return render(
        request,
        'sehifeler/ana_sehife.html',
        {
            'populyar_kitablar': populyar_kitablar,
            'son_kitablar': son_kitablar,
        }
    )

@user_passes_test(lambda u: u.is_staff)
def kitablar_siyahisi(request):
    kitablar = Kitablar.objects.annotate(
        favori_sayi=Count(
            'djangofavoriler',
            distinct=True
        ),
        oxu_siyahisi_sayi=Count(
            'django_oxu_siyahisi',
            distinct=True
        ),
        baxish_sayi=Count(
            'kitab_baxislar',
            distinct=True
        )
    )

    axtaris = request.GET.get('q', '')
    janr_id = request.GET.get('janr', '')
    muellif_id = request.GET.get('muellif', '')
    siralama = request.GET.get('siralama', '')

    if axtaris:
        kitablar = kitablar.filter(
            Q(kitab_adi__icontains=axtaris) |
            Q(muellif__ad_soyad__icontains=axtaris)
        )

    if janr_id:
        kitablar = kitablar.filter(janr_id=janr_id)

    if muellif_id:
        kitablar = kitablar.filter(muellif_id=muellif_id)

    siralama_secimleri = {
        'ad': 'kitab_adi',
        'favori': '-favori_sayi',
        'oxu': '-oxu_siyahisi_sayi',
        'baxis': '-baxish_sayi',
    }

    if siralama in siralama_secimleri:
        kitablar = kitablar.order_by(
            siralama_secimleri[siralama]
        )
    else:
        kitablar = kitablar.order_by('kitab_adi')

    return render(
        request,
        'sehifeler/kitablar_siyahisi.html',
        {
            'kitablar': kitablar,
            'janrlar': Janrlar.objects.all(),
            'muellifler': Muellifler.objects.all(),
            'axtaris': axtaris,
            'secili_janr': janr_id,
            'secili_muellif': muellif_id,
            'secili_siralama': siralama,
        }
    )




def kitab_kataloqu(request):
    siralama = request.GET.get('siralama', '').strip()
    edebiyyat_novu_id = request.GET.get('edebiyyat_novu', '').strip()

    kitablar = Kitablar.objects.annotate(
        favori_sayi=Count('djangofavoriler', distinct=True),
        baxis_sayi=Count('kitab_baxislar', distinct=True),
        orta_qiymet=Avg('oxunmus_kitablar__qiymet')
    )

    axtaris = request.GET.get('q', '').strip()
    janr_id = request.GET.get('janr', '').strip()
    muellif_id = request.GET.get('muellif', '').strip()

    # Ədəbiyyat növünə görə filtr
    if edebiyyat_novu_id:
        kitablar = kitablar.filter(
            edebiyyat_novu_id=edebiyyat_novu_id
        )

    if axtaris:
        kitablar = kitablar.filter(
            Q(kitab_adi__icontains=axtaris) |
            Q(muellif__ad_soyad__icontains=axtaris)
        )

    if janr_id:
        kitablar = kitablar.filter(janr_id=janr_id)

    if muellif_id:
        kitablar = kitablar.filter(muellif_id=muellif_id)

    if siralama == 'en_cox_baxilan':
        kitablar = kitablar.order_by('-baxis_sayi', 'kitab_adi')

    elif siralama == 'en_yuksek_qiymet':
        kitablar = kitablar.order_by('-orta_qiymet', 'kitab_adi')

    elif siralama == 'en_yeni':
        kitablar = kitablar.order_by('-elave_tarixi')

    else:
        kitablar = kitablar.order_by('kitab_adi')

    return render(
        request,
        'sehifeler/kitab_kataloqu.html',
        {
            'kitablar': kitablar,
            'janrlar': Janrlar.objects.all(),
            'muellifler': Muellifler.objects.all(),
            'axtaris': axtaris,
            'secili_janr': janr_id,
            'secili_muellif': muellif_id,
            'siralama': siralama,
            'edebiyyat_novleri': EdebiyyatNovleri.objects.all(),
            'secili_edebiyyat_novu': edebiyyat_novu_id,
        }
    )


def dashboard(request):
    muellif_form = MuellifForm()
    janr_form = JanrForm()
    kitab_form = KitabForm()
    modal_open = ''

    if request.method == 'POST':
        form_type = request.POST.get('form_type')

        if form_type == 'muellif':
            muellif_form = MuellifForm(request.POST)

            if muellif_form.is_valid():
                try:
                    muellif_form.save()

                    DashboardActivity.objects.create(
                        fealiyyet='Yeni müəllif əlavə edildi.'
                    )

                    messages.success(
                        request,
                        'Müəllif uğurla əlavə edildi.'
                    )
                    return redirect('dashboard')

                except Exception as e:
                    messages.error(
                        request,
                        f'Müəllif əlavə edilərkən xəta: {e}'
                    )
            else:
                print("MUƏLLİF FORM XƏTASI:", muellif_form.errors)

            modal_open = 'muellif'

        elif form_type == 'janr':
            janr_form = JanrForm(request.POST)

            if janr_form.is_valid():
                janr_form.save()

                DashboardActivity.objects.create(
                    fealiyyet='Yeni janr əlavə edildi.'
                )

                messages.success(
                    request,
                    'Janr uğurla əlavə edildi.'
                )
                return redirect('dashboard')

            modal_open = 'janr'

        elif form_type == 'kitab':
            kitab_form = KitabForm(
                request.POST,
                request.FILES
            )

            if kitab_form.is_valid():
                try:
                    kitab_form.save()

                    DashboardActivity.objects.create(
                        fealiyyet='Yeni kitab əlavə edildi.'
                    )

                    messages.success(
                        request,
                        'Kitab uğurla əlavə edildi.'
                    )

                    return redirect('dashboard')

                except Exception as e:
                    messages.error(
                        request,
                        f'Kitab əlavə edilərkən xəta: {e}'
                    )

            else:
                print("KİTAB FORM XƏTASI:", kitab_form.errors)

            modal_open = 'kitab'

    melumatlar = {
        'kitab_sayi': Kitablar.objects.count(),
        'istifadeci_sayi': User.objects.filter(
            is_superuser=False
        ).count(),
        'muellif_sayi': Muellifler.objects.count(),
        'janr_sayi': Janrlar.objects.count(),
        'favori_sayi': Favoriler.objects.count(),
        'oxu_siyahisi_sayi': DjangoOxuSiyahisi.objects.count(),
        'rey_sayi': Reyler.objects.count(),
        'teklif_sayi': KitabTeklifleri.objects.count(),
        'son_kitablar': Kitablar.objects.order_by('-kitab_id')[:5],
        'son_fealiyyetler': DashboardActivity.objects.all()[:5],
        'muellif_form': muellif_form,
        'janr_form': janr_form,
        'kitab_form': kitab_form,
        'modal_open': modal_open,
    }

    return render(
        request,
        'sehifeler/index.html',
        melumatlar
    )

def muellifler_sehifesi(request):
    muellifler = Muellifler.objects.annotate(
        kitab_sayi=Count('kitablar')
    ).order_by('ad_soyad')

    return render(
        request,
        'sehifeler/muellifler.html',
        {'muellifler': muellifler}
    )


@user_passes_test(lambda u: u.is_staff)
def muellif_redakte(request, muellif_id):
    muellif = get_object_or_404(
        Muellifler,
        muellif_id=muellif_id
    )

    if request.method == 'POST':
        form = MuellifForm(
            request.POST,
            instance=muellif
        )

        if form.is_valid():
            form.save()
            return redirect('muellifler')

    else:
        form = MuellifForm(instance=muellif)

    return render(
        request,
        'sehifeler/muellif_redakte.html',
        {'form': form, 'muellif': muellif}
    )


@user_passes_test(lambda u: u.is_staff)
def muellif_sil(request, muellif_id):
    muellif = get_object_or_404(
        Muellifler,
        muellif_id=muellif_id
    )

    kitab_var = Kitablar.objects.filter(muellif=muellif).exists()

    if request.method == 'POST':
        if not kitab_var:
            muellif_adi = muellif.ad_soyad
            muellif.delete()

            messages.success(
                request,
                f'"{muellif_adi}" müəllifi uğurla silindi!'
            )

        return redirect('muellifler')

    return redirect('muellifler')


def janrlar_sehifesi(request):
    janrlar = Janrlar.objects.annotate(
        kitab_sayi=Count('kitablar')
    ).order_by('janr_adi')

    for janr in janrlar:
        janr.kitab_var = janr.kitab_sayi > 0

    return render(
        request,
        'sehifeler/janrlar.html',
        {'janrlar': janrlar}
    )

@user_passes_test(lambda u: u.is_staff)
def janr_redakte(request, janr_id):
    janr = get_object_or_404(Janrlar, janr_id=janr_id)

    if request.method == 'POST':
        form = JanrForm(
            request.POST,
            instance=janr
        )

        if form.is_valid():
            form.save()
            return redirect('janrlar')

    else:
        form = JanrForm(instance=janr)

    return render(
        request,
        'sehifeler/janr_redakte.html',
        {'form': form, 'janr': janr}
    )


@user_passes_test(lambda u: u.is_staff)
def janr_sil(request, janr_id):
    janr = get_object_or_404(Janrlar, janr_id=janr_id)

    if request.method == 'POST':
        kitab_var = Kitablar.objects.filter(janr=janr).exists()

        if not kitab_var:
            janr_adi = janr.janr_adi
            janr.delete()

            messages.success(
                request,
                f'"{janr_adi}" janrı uğurla silindi!'
            )

        return redirect('janrlar')

    return redirect('janrlar')


def qeydiyyat(request):
    if request.method == 'POST':
        form = QeydiyyatForm(request.POST)

        if form.is_valid():
            istifadeci = form.save()
            login(request, istifadeci)

            messages.success(
                request,
                'Qeydiyyat uğurla tamamlandı!'
            )

            return redirect('ana_sehife')

    else:
        form = QeydiyyatForm()

    return render(
        request,
        'sehifeler/qeydiyyat.html',
        {'form': form}
    )


def giris(request):
    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            istifadeci = form.get_user()
            login(request, istifadeci)

            return redirect('ana_sehife')

    else:
        form = AuthenticationForm()

    return render(
        request,
        'sehifeler/giris.html',
        {'form': form}
    )


def cixis(request):
    if request.method == 'POST':
        logout(request)
        return redirect('ana_sehife')

    return redirect('ana_sehife')

@login_required
@user_passes_test(lambda u: u.is_superuser)
def istifadeciler(request):
    istifadeciler = User.objects.all().order_by('-date_joined')

    return render(
        request,
        'sehifeler/istifadeciler.html',
        {'istifadeciler': istifadeciler}
    )


@user_passes_test(lambda u: u.is_superuser)
@require_POST
def admin_status_deyis(request, user_id):
    istifadeci = get_object_or_404(User, id=user_id)

    if istifadeci.is_superuser:
        messages.error(
            request,
            'Superadmin statusu dəyişdirilə bilməz.'
        )
        return redirect('istifadeciler')

    istifadeci.is_staff = not istifadeci.is_staff
    istifadeci.save()

    if istifadeci.is_staff:
        messages.success(request, 'İstifadəçiyə adminlik verildi.')
    else:
        messages.success(request, 'Adminlik geri alındı.')

    return redirect('istifadeciler')


@user_passes_test(lambda u: u.is_superuser)
@require_POST
def istifadeci_sil(request, user_id):
    istifadeci = get_object_or_404(User, id=user_id)

    if istifadeci.is_superuser or istifadeci == request.user:
        messages.error(
            request,
            'Bu hesabı silmək mümkün deyil.'
        )
        return redirect('istifadeciler')

    istifadeci.delete()

    messages.success(
        request,
        'İstifadəçi uğurla silindi.'
    )

    return redirect('istifadeciler')

@user_passes_test(lambda u: u.is_staff)
def reyler_sehifesi(request):

    reyler = OxunmusKitablar.objects.filter(
        qiymet__isnull=False
    ).exclude(
        qiymet=0
    ).select_related(
        'istifadeci',
        'kitab'
    ).order_by('-oxunma_tarixi')

    print("REYLER SAYI:", reyler.count())
    print("REYLER:", list(reyler.values(
        'kitab__kitab_adi',
        'qiymet',
        'rey_metni'
    )))

    return render(
        request,
        'sehifeler/reyler.html',
        {'reyler': reyler}
    )


@user_passes_test(lambda u: u.is_staff)
@require_POST
def admin_rey_sil(request, rey_id):

    rey = get_object_or_404(
        OxunmusKitablar,
        pk=rey_id
    )

    rey.delete()

    messages.success(request, 'Rəy uğurla silindi.')

    return redirect('reyler')

@user_passes_test(lambda u: u.is_staff)

def sayt_teklifleri_sehifesi(request):
    teklifler = SaytTeklifleri.objects.select_related(
        'istifadeci'
    ).all()

    return render(
        request,
        'sehifeler/sayt_teklifleri.html',
        {'teklifler': teklifler}
    )

@user_passes_test(lambda u: u.is_staff)
def teklif_status_deyis(request, teklif_id):
    if request.method == 'POST':
        teklif = get_object_or_404(SaytTeklifleri, pk=teklif_id)

        yeni_status = request.POST.get('status')

        if yeni_status in ['Gözləyir', 'Baxılır', 'Həll edildi']:
            teklif.status = yeni_status
            teklif.save()
            messages.success(request, 'Təklifin statusu yeniləndi.')

    return redirect('sayt_teklifleri')

@user_passes_test(lambda u: u.is_staff)
@require_POST
def teklif_cavabla(request, teklif_id):
    teklif = get_object_or_404(SaytTeklifleri, pk=teklif_id)

    cavab = request.POST.get('admin_cavabi', '').strip()

    if cavab:
        teklif.admin_cavabi = cavab
        teklif.save(update_fields=['admin_cavabi'])
        messages.success(request, 'Cavab uğurla göndərildi.')
    else:
        messages.error(request, 'Cavab boş ola bilməz.')

    return redirect('sayt_teklifleri')


@login_required(login_url='giris')
def oxu_siyahisi(request):
    kitablar = DjangoOxuSiyahisi.objects.filter(
        istifadeci=request.user
    ).select_related('kitab')

    return render(
        request,
        'sehifeler/oxu_siyahisi.html',
        {'kitablar': kitablar}
    )


@login_required(login_url='giris')
@require_POST
def oxu_siyahisine_elave(request, kitab_id):
    kitab = get_object_or_404(Kitablar, kitab_id=kitab_id)

    oxu, yaradildi = DjangoOxuSiyahisi.objects.get_or_create(
        istifadeci=request.user,
        kitab=kitab
    )

    if yaradildi:
        messages.success(request, 'Kitab oxu siyahısına əlavə edildi.')
    else:
        messages.info(request, 'Bu kitab artıq oxu siyahındadır.')

    return redirect('kitab_detallari', kitab_id=kitab_id)


@login_required(login_url='giris')
@require_POST
def oxu_siyahisindan_cixar(request, kitab_id):
    kitab = get_object_or_404(Kitablar, kitab_id=kitab_id)

    DjangoOxuSiyahisi.objects.filter(
        istifadeci=request.user,
        kitab=kitab
    ).delete()

    messages.success(request, 'Kitab oxuma siyahısından çıxarıldı.')

    return redirect('kitab_detallari', kitab_id=kitab_id)



@login_required(login_url='giris')
def oxuduqlarim(request):
    kitablar = OxunmusKitablar.objects.filter(
        istifadeci=request.user
    ).select_related('kitab')

    sevimli_kitab_idleri = set(
        DjangoFavoriler.objects.filter(
            istifadeci=request.user
        ).values_list('kitab_id', flat=True)
    )

    return render(
        request,
        'sehifeler/oxuduqlarim.html',
        {
            'kitablar': kitablar,
            'sevimli_kitab_idleri': sevimli_kitab_idleri
        }
    )



@login_required(login_url='giris')
@require_POST
def kitabi_oxunmus_kimi_qeyd_et(request, kitab_id):
    kitab = get_object_or_404(Kitablar, kitab_id=kitab_id)

    qiymet_raw = request.POST.get('qiymet', '').strip()
    rey_metni = request.POST.get('rey_metni', '').strip()

    # Kitabı oxunmuş kimi qeyd et
    oxunmus, yaradildi = OxunmusKitablar.objects.get_or_create(
        istifadeci=request.user,
        kitab=kitab,
        defaults={
            'qiymet': None,
            'rey_metni': ''
        }
    )

    # İstifadəçi qiymət veribsə, yoxla və yadda saxla
    if qiymet_raw:
        try:
            qiymet = int(qiymet_raw)
        except (TypeError, ValueError):
            messages.error(request, 'Yanlış qiymət seçimi!')
            return redirect('kitab_detallari', kitab_id=kitab_id)

        if qiymet not in [1, 2, 3, 4, 5]:
            messages.error(request, '1–5 arasında ulduz qiyməti seç.')
            return redirect('kitab_detallari', kitab_id=kitab_id)

        oxunmus.qiymet = qiymet
        oxunmus.rey_metni = rey_metni
        oxunmus.save()

    DjangoOxuSiyahisi.objects.filter(
        istifadeci=request.user,
        kitab=kitab
    ).delete()

    if qiymet_raw:
        messages.success(request, 'Kitab oxunmuş kimi qeyd edildi və qiymətləndirmən yadda saxlanıldı!')
    elif yaradildi:
        messages.success(request, 'Kitab Oxuduqlarım bölməsinə əlavə edildi!')
    else:
        messages.success(request, 'Bu kitab artıq Oxuduqlarım bölməsindədir!')

    return redirect('kitab_detallari', kitab_id=kitab_id)


@login_required(login_url='giris')
def menim_muracietlerim(request):

    if request.method == 'POST':
        movzu = request.POST.get('movzu', '').strip()
        mesaj = request.POST.get('mesaj', '').strip()

        if movzu and mesaj:
            SaytTeklifleri.objects.create(
                istifadeci=request.user,
                movzu=movzu,
                mesaj=mesaj
            )

            messages.success(
                request,
                'Təklifin uğurla göndərildi!'
            )
        else:
            messages.error(
                request,
                'Mövzu və mesaj boş ola bilməz.'
            )

        return redirect('/menim-muracietlerim/#teklifler')

    teklifler = SaytTeklifleri.objects.filter(
        istifadeci=request.user
    ).order_by('-tarix')

    reyler = OxunmusKitablar.objects.filter(
        istifadeci=request.user,
        qiymet__isnull=False
        ).exclude(
            qiymet=0
        ).select_related('kitab').order_by('-oxunma_tarixi')
    return render(
           request,
        'sehifeler/menim_muracietlerim.html',
        {
            'teklifler': teklifler,
            'reyler': reyler,
        }
    )


@login_required(login_url='giris')
@require_POST
def rey_sil(request, rey_id):
    rey = get_object_or_404(
        OxunmusKitablar,
        id=rey_id,
        istifadeci=request.user
    )

    rey.delete()

    messages.success(request, 'Rəyin silindi.')

    return redirect('/menim-muracietlerim/#reyler')


@login_required(login_url='giris')
@require_POST
def teklif_sil(request, teklif_id):
    teklif = get_object_or_404(
        SaytTeklifleri,
        id=teklif_id,
        istifadeci=request.user
    )

    teklif.delete()

    messages.success(request, 'Təklifin silindi.')

    return redirect('/menim-muracietlerim/#teklifler')


@login_required(login_url='giris')
def profil(request):

    profil_melumatlari, yaradildi = IstifadeciProfili.objects.get_or_create(
        istifadeci=request.user
    )

    favoriler = DjangoFavoriler.objects.filter(
        istifadeci=request.user
    ).select_related('kitab')

    oxuduqlarim = OxunmusKitablar.objects.filter(
        istifadeci=request.user
    ).select_related('kitab')

    oxu_siyahisi = DjangoOxuSiyahisi.objects.filter(
        istifadeci=request.user
    ).select_related('kitab')

    # İstifadəçi adı və e-poçt ünvanının dəyişdirilməsi
    if request.method == 'POST' and request.POST.get('form_type') == 'melumatlari_yenile':

        melumat_form = ProfilMelumatlariForm(
            request.POST,
            instance=request.user
        )

        sifre_form = ProfilSifreDeyisForm(user=request.user)

        if melumat_form.is_valid():
            melumat_form.save()
            messages.success(
                request,
                'Hesab məlumatlarınız uğurla yeniləndi!'
            )
            return redirect('profil')

    else:
        melumat_form = ProfilMelumatlariForm(
            instance=request.user
        )

        sifre_form = ProfilSifreDeyisForm(
            user=request.user
        )

    # Şifrənin dəyişdirilməsi
    if request.method == 'POST' and request.POST.get('form_type') == 'sifreni_yenile':

        sifre_form = ProfilSifreDeyisForm(
            user=request.user,
            data=request.POST
        )

        melumat_form = ProfilMelumatlariForm(
            instance=request.user
        )

        if sifre_form.is_valid():
            istifadeci = sifre_form.save()

            update_session_auth_hash(
                request,
                istifadeci
            )

            messages.success(
                request,
                'Şifrəniz uğurla dəyişdirildi!'
            )
            return redirect('profil')

    return render(
        request,
        'sehifeler/profil.html',
        {
            'profil_melumatlari': profil_melumatlari,
            'favoriler': favoriler,
            'oxuduqlarim': oxuduqlarim,
            'oxu_siyahisi': oxu_siyahisi,
            'melumat_form': melumat_form,
            'sifre_form': sifre_form,
        }
    )

@login_required(login_url='giris')
@require_POST
def avatar_deyis(request):
    avatar = request.POST.get('avatar')

    icaze_verilen_avatarlar = [
        f'avatar{i}.jpg' for i in range(1, 11)
    ]

    if avatar in icaze_verilen_avatarlar:
        profil, yaradildi = IstifadeciProfili.objects.get_or_create(
            istifadeci=request.user
        )

        profil.avatar = avatar
        profil.save()

        messages.success(request, 'Profil şəkliniz yeniləndi!')
    else:
        messages.error(request, 'Yanlış şəkil seçimi!')

    return redirect('profil')


def haqqimizda(request):
    return render(request, 'sehifeler/haqqimizda.html')
