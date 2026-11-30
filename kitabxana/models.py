
from django.db import models
from django.conf import settings


class Istifadeciler(models.Model):
    istifadeci_id = models.AutoField(
        db_column='İstifadəçiID',
        primary_key=True
    )
    istifadeci_adi = models.CharField(
        db_column='İstifadəçiAdı',
        unique=True,
        max_length=50
    )
    email = models.CharField(
        db_column='Email',
        unique=True,
        max_length=100
    )
    sifre_hash = models.CharField(
        db_column='ŞifrəHash',
        max_length=255
    )
    ad_soyad = models.CharField(
        db_column='AdSoyad',
        max_length=100,
        blank=True,
        null=True
    )
    haqqinda = models.CharField(
        db_column='Haqqında',
        max_length=500,
        blank=True,
        null=True
    )
    profil_sekli = models.CharField(
        db_column='ProfilŞəkli',
        max_length=255,
        blank=True,
        null=True
    )
    rol = models.CharField(
        db_column='Rol',
        max_length=20,
        blank=True,
        null=True
    )
    qeydiyyat_tarixi = models.DateTimeField(
        db_column='QeydiyyatTarixi',
        blank=True,
        null=True
    )
    aktivdir = models.BooleanField(
        db_column='Aktivdir',
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'İstifadəçilər'


class Muellifler(models.Model):
    muellif_id = models.AutoField(
        db_column='MüəllifID',
        primary_key=True
    )
    ad_soyad = models.CharField(db_column='AdSoyad', max_length=100)
    dogum_tarixi = models.DateField(
        db_column='DoğumTarixi',
        blank=True,
        null=True
    )
    olke = models.CharField(
        db_column='Ölkə',
        max_length=50,
        blank=True,
        null=True
    )
    haqqinda = models.CharField(
        db_column='Haqqında',
        max_length=500,
        blank=True,
        null=True
    )

    def __str__(self):
        return self.ad_soyad

    class Meta:
        managed = False
        db_table = 'Müəlliflər'


class Janrlar(models.Model):
    janr_id = models.AutoField(db_column='JanrID', primary_key=True)
    janr_adi = models.CharField(
        db_column='JanrAdı',
        unique=True,
        max_length=50
    )
    tesvir = models.CharField(
        db_column='Təsvir',
        max_length=300,
        blank=True,
        null=True
    )

    def __str__(self):
        return self.janr_adi

    class Meta:
        managed = False
        db_table = 'Janrlar'


class EdebiyyatNovleri(models.Model):
    edebiyyat_novu_id = models.AutoField(
        db_column='EdebiyyatNovuID',
        primary_key=True
    )

    edebiyyat_novu_adi = models.CharField(
        db_column='EdebiyyatNovuAdi',
        max_length=50,
        unique=True
    )

    def __str__(self):
        return self.edebiyyat_novu_adi

    class Meta:
        db_table = 'EdebiyyatNovleri'


class Kitablar(models.Model):
    kitab_id = models.AutoField(db_column='KitabID', primary_key=True)
    kitab_adi = models.CharField(db_column='KitabAdı', max_length=150)
    muellif = models.ForeignKey(
        Muellifler,
        models.DO_NOTHING,
        db_column='MüəllifID'
    )
    janr = models.ForeignKey(
        Janrlar,
        models.DO_NOTHING,
        db_column='JanrID'
    )

    edebiyyat_novu = models.ForeignKey(
        EdebiyyatNovleri,
        models.DO_NOTHING,
        db_column='EdebiyyatNovuID',
        blank=True,
        null=True
    )
    kitab_dili = models.CharField(
    db_column='KitabDili',
    max_length=30,
    choices=[
        ('Azərbaycan dili', 'Azərbaycan dili'),
        ('Türk dili', 'Türk dili'),
        ('İngilis dili', 'İngilis dili'),
    ],
    blank=True,
    null=True
)

    tesvir = models.CharField(
        db_column='Təsvir',
        max_length=1000,
        blank=True,
        null=True
    )
    uz_qabi = models.CharField(
        db_column='ÜzQabı',
        max_length=255,
        blank=True,
        null=True
    )
    pdf_fayl = models.CharField(
        db_column='PDFFayl',
        max_length=255,
        db_collation='SQL_Latin1_General_CP1_CI_AS',
        blank=True,
        null=True
    )
    sehife_sayi = models.IntegerField(
        db_column='SəhifəSayı',
        blank=True,
        null=True
    )
    
    elave_tarixi = models.DateTimeField(
        db_column='ƏlavəTarixi',
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'Kitablar'


class Favoriler(models.Model):
    favori_id = models.AutoField(db_column='FavoriID', primary_key=True)
    istifadeci = models.ForeignKey(
        Istifadeciler,
        models.DO_NOTHING,
        db_column='İstifadəçiID'
    )
    kitab = models.ForeignKey(
        Kitablar,
        models.DO_NOTHING,
        db_column='KitabID'
    )
    elave_tarixi = models.DateTimeField(
        db_column='ƏlavəTarixi',
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'Favorilər'
        unique_together = (('istifadeci', 'kitab'),)


class OxuSiyahisi(models.Model):
    siyahi_id = models.AutoField(db_column='SiyahıID', primary_key=True)
    istifadeci = models.ForeignKey(
        Istifadeciler,
        models.DO_NOTHING,
        db_column='İstifadəçiID'
    )
    kitab = models.ForeignKey(
        Kitablar,
        models.DO_NOTHING,
        db_column='KitabID'
    )
    elave_tarixi = models.DateTimeField(
        db_column='ƏlavəTarixi',
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'OxuSiyahısı'
        unique_together = (('istifadeci', 'kitab'),)


class OxuTarixcesi(models.Model):
    tarixce_id = models.AutoField(
        db_column='TarixçəID',
        primary_key=True
    )
    istifadeci = models.ForeignKey(
        Istifadeciler,
        models.DO_NOTHING,
        db_column='İstifadəçiID'
    )
    kitab = models.ForeignKey(
        Kitablar,
        models.DO_NOTHING,
        db_column='KitabID'
    )
    baslama_tarixi = models.DateTimeField(
        db_column='BaşlamaTarixi',
        blank=True,
        null=True
    )
    son_oxunma_tarixi = models.DateTimeField(
        db_column='SonOxunmaTarixi',
        blank=True,
        null=True
    )
    oxunub = models.BooleanField(
        db_column='Oxunub',
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'OxuTarixçəsi'
        unique_together = (('istifadeci', 'kitab'),)


class Reyler(models.Model):
    rey_id = models.AutoField(db_column='RəyID', primary_key=True)
    istifadeci = models.ForeignKey(
        Istifadeciler,
        models.DO_NOTHING,
        db_column='İstifadəçiID'
    )
    kitab = models.ForeignKey(
        Kitablar,
        models.DO_NOTHING,
        db_column='KitabID'
    )
    qiymet = models.IntegerField(db_column='Qiymət')
    rey_metni = models.CharField(
        db_column='RəyMətni',
        max_length=1000,
        blank=True,
        null=True
    )
    rey_tarixi = models.DateTimeField(
        db_column='RəyTarixi',
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'Rəylər'
        unique_together = (('istifadeci', 'kitab'),)


class Izlemeler(models.Model):
    izleme_id = models.AutoField(db_column='İzləməID', primary_key=True)
    izleyen = models.ForeignKey(
        Istifadeciler,
        models.DO_NOTHING,
        db_column='İzləyənID',
        related_name='izledikleri'
    )
    izlenilen = models.ForeignKey(
        Istifadeciler,
        models.DO_NOTHING,
        db_column='İzlənilənID',
        related_name='izleyenleri'
    )
    izleme_tarixi = models.DateTimeField(
        db_column='İzləməTarixi',
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'İzləmələr'
        unique_together = (('izleyen', 'izlenilen'),)


class KitabTeklifleri(models.Model):
    teklif_id = models.AutoField(db_column='TəklifID', primary_key=True)
    istifadeci = models.ForeignKey(
        Istifadeciler,
        models.DO_NOTHING,
        db_column='İstifadəçiID'
    )
    kitab_adi = models.CharField(db_column='KitabAdı', max_length=150)
    muellif_adi = models.CharField(db_column='MüəllifAdı', max_length=100)
    janr = models.ForeignKey(
        Janrlar,
        models.DO_NOTHING,
        db_column='JanrID',
        blank=True,
        null=True
    )
    tesvir = models.CharField(
        db_column='Təsvir',
        max_length=1000,
        blank=True,
        null=True
    )
    pdf_fayl = models.CharField(
        db_column='PDFFayl',
        max_length=255,
        blank=True,
        null=True
    )
    teklif_tarixi = models.DateTimeField(
        db_column='TəklifTarixi',
        blank=True,
        null=True
    )
    status = models.CharField(
        db_column='Status',
        max_length=20,
        blank=True,
        null=True
    )
    admin_qeydi = models.CharField(
        db_column='AdminQeydi',
        max_length=500,
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'KitabTəklifləri'


class Bildirisler(models.Model):
    bildiris_id = models.AutoField(
        db_column='BildirişID',
        primary_key=True
    )
    istifadeci = models.ForeignKey(
        Istifadeciler,
        models.DO_NOTHING,
        db_column='İstifadəçiID'
    )
    gonderen = models.ForeignKey(
        Istifadeciler,
        models.DO_NOTHING,
        db_column='GöndərənID',
        related_name='gonderdiyi_bildirisler',
        blank=True,
        null=True
    )
    basliq = models.CharField(db_column='Başlıq', max_length=150)
    mezmun = models.CharField(db_column='Məzmun', max_length=500)
    bildiris_novu = models.CharField(
        db_column='BildirişNövü',
        max_length=50,
        blank=True,
        null=True
    )
    oxunub = models.BooleanField(
        db_column='Oxunub',
        blank=True,
        null=True
    )
    tarix = models.DateTimeField(
        db_column='Tarix',
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'Bildirişlər'


class Elfecinler(models.Model):
    elfecin_id = models.AutoField(
        db_column='ƏlfəcinID',
        primary_key=True
    )
    istifadeci = models.ForeignKey(
        Istifadeciler,
        models.DO_NOTHING,
        db_column='İstifadəçiID'
    )
    kitab = models.ForeignKey(
        Kitablar,
        models.DO_NOTHING,
        db_column='KitabID'
    )
    sehife_nomresi = models.IntegerField(db_column='SəhifəNömrəsi')
    qeyd = models.CharField(
        db_column='Qeyd',
        max_length=500,
        blank=True,
        null=True
    )
    yaradılma_tarixi = models.DateTimeField(
        db_column='YaradılmaTarixi',
        blank=True,
        null=True
    )

    class Meta:
        managed = False
        db_table = 'Əlfəcinlər'
        unique_together = (('istifadeci', 'kitab', 'sehife_nomresi'),)

class DjangoFavoriler(models.Model):

    istifadeci = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    kitab = models.ForeignKey(
        Kitablar,
        on_delete=models.CASCADE
    )

    elave_tarixi = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        unique_together = (('istifadeci', 'kitab'),)

    def __str__(self):
        return f'{self.istifadeci} - {self.kitab}'

class DashboardActivity(models.Model):
    fealiyyet = models.CharField(max_length=255)
    tarix = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-tarix']

    def __str__(self):
        return self.fealiyyet

class KitabBaxislar(models.Model):
    kitab = models.ForeignKey(
        Kitablar,
        on_delete=models.CASCADE,
        related_name='kitab_baxislar'
    )
    istifadeci = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        blank=True,
        null=True
    )
    sessiya_id = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )
    tarix = models.DateTimeField(auto_now_add=True)

    class Meta:
           ordering = ['-tarix']
           constraints = [
                models.UniqueConstraint(
                    fields=['kitab', 'istifadeci'],
                    condition=models.Q(istifadeci__isnull=False),
                    name='unikal_istifadeci_kitab_baxisi'
                ),
                models.UniqueConstraint(
                    fields=['kitab', 'sessiya_id'],
                    condition=models.Q(sessiya_id__isnull=False),
                    name='unikal_sessiya_kitab_baxisi'
                ),
        ]
    def __str__(self):
           return f'{self.kitab.kitab_adi} - baxış'

class SaytTeklifleri(models.Model):
    istifadeci = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    movzu = models.CharField(max_length=150)
    mesaj = models.TextField()
    tarix = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        default='Gözləyir'
    )

    admin_cavabi = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-tarix']

    def __str__(self):
        return self.movzu


class DjangoOxuSiyahisi(models.Model):
    istifadeci = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='django_oxu_siyahisi'
    )

    kitab = models.ForeignKey(
        Kitablar,
        on_delete=models.CASCADE,
        related_name='django_oxu_siyahisi'
    )

    elave_tarixi = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (('istifadeci', 'kitab'),)
        ordering = ['-elave_tarixi']

    def __str__(self):
        return f'{self.istifadeci} - {self.kitab}'


class OxunmusKitablar(models.Model):
    QIYMET_SECIMLERI = [
        (1, '1 ulduz'),
        (2, '2 ulduz'),
        (3, '3 ulduz'),
        (4, '4 ulduz'),
        (5, '5 ulduz'),
    ]

    istifadeci = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='oxunmus_kitablar'
    )

    kitab = models.ForeignKey(
        Kitablar,
        on_delete=models.CASCADE,
        related_name='oxunmus_kitablar'
    )

    qiymet = models.PositiveSmallIntegerField(
    choices=QIYMET_SECIMLERI,
    blank=True,
    null=True
)

    rey_metni = models.TextField(
        blank=True,
        null=True
    )

    oxunma_tarixi = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (('istifadeci', 'kitab'),)
        ordering = ['-oxunma_tarixi']

    def __str__(self):
        return f'{self.istifadeci} - {self.kitab} ({self.qiymet}/5)'

class IstifadeciProfili(models.Model):
    istifadeci = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profil_melumatlari'
    )

    avatar = models.CharField(
        max_length=100,
        default='avatar1.jpg'
    )

    class Meta:
        db_table = 'istifadeci_profilleri'

    def __str__(self):
        return self.istifadeci.username

    