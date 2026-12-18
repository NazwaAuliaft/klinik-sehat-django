from django.db import models
from django.utils import timezone


class Pasien(models.Model):
    JK_CHOICES = [('L', 'Laki-laki'), ('P', 'Perempuan')]
    GOL_DARAH_CHOICES = [
        ('A', 'A'), ('B', 'B'), ('AB', 'AB'), ('O', 'O'), ('-', 'Tidak tahu'),
    ]

    no_rm = models.CharField('No. RM', max_length=20, unique=True, editable=False)
    nik = models.CharField('NIK', max_length=16, unique=True)
    nama = models.CharField('Nama lengkap', max_length=100)
    jenis_kelamin = models.CharField(max_length=1, choices=JK_CHOICES)
    tanggal_lahir = models.DateField()
    alamat = models.TextField()
    no_hp = models.CharField('No. HP', max_length=15)
    golongan_darah = models.CharField(
        max_length=2, choices=GOL_DARAH_CHOICES, default='-'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Pasien'

    def save(self, *args, **kwargs):
        if not self.no_rm:
            last = Pasien.objects.order_by('-id').first()
            nomor = (last.id + 1) if last else 1
            self.no_rm = f'RM-{nomor:05d}'
        super().save(*args, **kwargs)

    @property
    def umur(self):
        today = timezone.localdate()
        t = self.tanggal_lahir
        return today.year - t.year - ((today.month, today.day) < (t.month, t.day))

    def __str__(self):
        return f'{self.no_rm} - {self.nama}'


class Dokter(models.Model):
    kode = models.CharField(max_length=20, unique=True, editable=False)
    nama = models.CharField('Nama dokter', max_length=100)
    spesialis = models.CharField(max_length=100, default='Umum')
    no_str = models.CharField('No. STR', max_length=30)
    no_hp = models.CharField('No. HP', max_length=15)
    jadwal_praktik = models.CharField(max_length=150, blank=True)
    aktif = models.BooleanField(default=True)

    class Meta:
        ordering = ['nama']
        verbose_name_plural = 'Dokter'

    def save(self, *args, **kwargs):
        if not self.kode:
            last = Dokter.objects.order_by('-id').first()
            nomor = (last.id + 1) if last else 1
            self.kode = f'DR-{nomor:03d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.nama} ({self.spesialis})'


class RekamMedis(models.Model):
    pasien = models.ForeignKey(
        Pasien, on_delete=models.PROTECT, related_name='rekam_medis'
    )
    dokter = models.ForeignKey(
        Dokter, on_delete=models.PROTECT, related_name='rekam_medis'
    )
    tanggal_kunjungan = models.DateTimeField(default=timezone.now)
    keluhan = models.TextField()
    tekanan_darah = models.CharField(
        max_length=10, blank=True, help_text='Contoh: 120/80'
    )
    suhu_badan = models.DecimalField(
        'Suhu (°C)', max_digits=4, decimal_places=1, null=True, blank=True
    )
    berat_badan = models.DecimalField(
        'Berat (kg)', max_digits=5, decimal_places=1, null=True, blank=True
    )
    diagnosa = models.TextField()
    tindakan = models.TextField(blank=True)
    catatan = models.TextField(blank=True)

    class Meta:
        ordering = ['-tanggal_kunjungan']
        verbose_name_plural = 'Rekam medis'

    def __str__(self):
        tgl = timezone.localtime(self.tanggal_kunjungan).strftime('%d/%m/%Y')
        return f'{self.pasien.nama} - {tgl}'


class ResepItem(models.Model):
    rekam_medis = models.ForeignKey(
        RekamMedis, on_delete=models.CASCADE, related_name='resep_items'
    )
    nama_obat = models.CharField(max_length=100)
    dosis = models.CharField(max_length=50, help_text='Contoh: 500 mg')
    jumlah = models.PositiveIntegerField(default=1)
    aturan_pakai = models.CharField(
        max_length=100, help_text='Contoh: 3 x 1 sesudah makan'
    )

    def __str__(self):
        return f'{self.nama_obat} ({self.jumlah})'