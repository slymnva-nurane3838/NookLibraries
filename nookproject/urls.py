
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

from kitabxana import views

from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.ana_sehife, name='ana_sehife'),

    # Şifrəni unutdum
    path(
        'sifremi-unutdum/',
        auth_views.PasswordResetView.as_view(
            template_name='sehifeler/sifremi_unutdum.html'
        ),
        name='password_reset'
    ),

    path(
        'sifremi-unutdum/gonderildi/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='sehifeler/sifremi_unutdum_gonderildi.html'
        ),
        name='password_reset_done'
    ),

    path(
        'sifre-yenile/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='sehifeler/sifre_yenile.html'
        ),
        name='password_reset_confirm'
    ),

    path(
        'sifre-yenilendi/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='sehifeler/sifre_yenilendi.html'
        ),
        name='password_reset_complete'
    ),

    path('', include('kitabxana.sehife_urls')),

    path(
        'kitab/<int:kitab_id>/pdf-sil/',
        views.kitab_pdf_sil,
        name='kitab_pdf_sil'
    ),

    path('reyler/', views.reyler_sehifesi, name='reyler'),
    path('sayt-teklifleri/', views.sayt_teklifleri_sehifesi, name='sayt_teklifleri'),
    path('admin-rey-sil/<int:rey_id>/', views.admin_rey_sil, name='admin_rey_sil'),
    path('teklif-status-deyis/<int:teklif_id>/', views.teklif_status_deyis, name='teklif_status_deyis'),
    path('menim-muracietlerim/', views.menim_muracietlerim, name='menim_muracietlerim'),
    path('profil/', views.profil, name='profil'),
    path('haqqimizda/', views.haqqimizda, name='haqqimizda'),
    path('teklif-cavabla/<int:teklif_id>/', views.teklif_cavabla, name='teklif_cavabla'),
    path('rey-sil/<int:rey_id>/', views.rey_sil, name='rey_sil'),
    path('teklif-sil/<int:teklif_id>/', views.teklif_sil, name='teklif_sil'),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
