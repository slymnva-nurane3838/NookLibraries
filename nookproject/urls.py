from django.contrib import admin
from django.urls import path, include

from kitabxana import views

from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.ana_sehife, name='ana_sehife'),

    path('', include('kitabxana.sehife_urls')),
    path('kitab/<int:kitab_id>/pdf-sil/', views.kitab_pdf_sil,name='kitab_pdf_sil'),
    path('reyler/', views.reyler_sehifesi, name='reyler'),
    path('sayt-teklifleri/', views.sayt_teklifleri_sehifesi, name='sayt_teklifleri'),
    path('admin-rey-sil/<int:rey_id>/', views.admin_rey_sil, name='admin_rey_sil'),
    path('teklif-status-deyis/<int:teklif_id>/',views.teklif_status_deyis,name='teklif_status_deyis'),
    path('menim-muracietlerim/', views.menim_muracietlerim, name='menim_muracietlerim'),
    path('profil/', views.profil, name='profil'),
    path('haqqimizda/', views.haqqimizda, name='haqqimizda'),
    path('teklif-cavabla/<int:teklif_id>/',views.teklif_cavabla,name='teklif_cavabla'),
    path('rey-sil/<int:rey_id>/', views.rey_sil, name='rey_sil'),
    path('teklif-sil/<int:teklif_id>/', views.teklif_sil, name='teklif_sil'),
]



if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )