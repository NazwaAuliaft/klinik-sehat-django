from django.contrib import admin

from .models import Dokter, Pasien, RekamMedis, ResepItem


class ResepItemInline(admin.TabularInline):
    model = ResepItem
    extra = 1


@admin.register(Pasien)
class PasienAdmin(admin.ModelAdmin):
    list_display = ('no_rm', 'nama', 'jenis_kelamin', 'no_hp')
    search_fields = ('no_rm', 'nama', 'nik')


@admin.register(Dokter)
class DokterAdmin(admin.ModelAdmin):
    list_display = ('kode', 'nama', 'spesialis', 'aktif')
    search_fields = ('kode', 'nama')


@admin.register(RekamMedis)
class RekamMedisAdmin(admin.ModelAdmin):
    list_display = ('pasien', 'dokter', 'tanggal_kunjungan')
    inlines = [ResepItemInline]