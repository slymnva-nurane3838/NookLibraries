from django.urls import path
from . import views

urlpatterns = [
    path(
       'dashboard/',
       views.dashboard,
       name='dashboard'
    ),
    path(
        'kitab/<int:kitab_id>/',
        views.kitab_detallari,
        name='kitab_detallari'
    ),

    path(
        'kitab/<int:kitab_id>/redakte/',
        views.kitab_redakte,
        name='kitab_redakte'
    ),

        path(
        'kitab/<int:kitab_id>/sil/',
        views.kitab_sil,
        name='kitab_sil'
    ),
        path(
        'muellifler/',
        views.muellifler_sehifesi,
        name='muellifler'
    ),

        path(
        'muellif/<int:muellif_id>/redakte/',
        views.muellif_redakte,
        name='muellif_redakte'
    ),

        path(
        'muellif/<int:muellif_id>/sil/',
        views.muellif_sil,
        name='muellif_sil'
    ),

        path(
        'janrlar/',
        views.janrlar_sehifesi,
        name='janrlar'
    ),

        path(
        'janr/<int:janr_id>/redakte/',
        views.janr_redakte,
        name='janr_redakte'
    ),
        path(
        'janr/<int:janr_id>/sil/',
        views.janr_sil,
        name='janr_sil'
    ),

        path(
        'qeydiyyat/',
        views.qeydiyyat,
        name='qeydiyyat'
    ),

    path(
        'giris/',
        views.giris,
        name='giris'
    ),

    path(
        'cixis/',
        views.cixis,
        name='cixis'
    ),

    path(
        'ana-sehife/',
        views.ana_sehife,
        name='ana_sehife'
    ),

    path(
        'favori-deyis/<int:kitab_id>/',
        views.favori_deyis,
        name='favori_deyis'
    ),

    path(
        'istifadeciler/',
        views.istifadeciler,
        name='istifadeciler'
    ),

    path('avatar-deyis/', views.avatar_deyis, name='avatar_deyis'),

    path(
    'admin-status/<int:user_id>/',
    views.admin_status_deyis,
    name='admin_status_deyis'
),

path(
    'istifadeci-sil/<int:user_id>/',
    views.istifadeci_sil,
    name='istifadeci_sil'
),

path(
    'kitablar-siyahisi/',
    views.kitablar_siyahisi,
    name='kitablar_siyahisi'
),

    path(
        'oxu-siyahisi/',
        views.oxu_siyahisi,
        name='oxu_siyahisi'
    ),

    path(
        'oxu-siyahisine-elave/<int:kitab_id>/',
        views.oxu_siyahisine_elave,
        name='oxu_siyahisine_elave'
    ),

    path(
        'oxuduqlarim/',
        views.oxuduqlarim,
        name='oxuduqlarim'
    ),

    path(
        'kitabi-oxunmus-kimi-qeyd-et/<int:kitab_id>/',
        views.kitabi_oxunmus_kimi_qeyd_et,
        name='kitabi_oxunmus_kimi_qeyd_et'
    ),

    path(
    'oxu-siyahisindan-cixar/<int:kitab_id>/',
    views.oxu_siyahisindan_cixar,
    name='oxu_siyahisindan_cixar'
),

    path(
        'oxuduqlarimdan-cixar/<int:kitab_id>/',
        views.oxuduqlarimdan_cixar,
        name='oxuduqlarimdan_cixar'
    ),

    path('kitablar/', views.kitab_kataloqu, name='kitab_kataloqu'),


]