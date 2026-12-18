from django import forms
from django.forms import inlineformset_factory

from .models import Dokter, Pasien, RekamMedis, ResepItem


class BootstrapMixin:
    """Menambahkan class Bootstrap 5 ke semua widget form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                css = 'form-check-input'
            elif isinstance(widget, forms.Select):
                css = 'form-select'
            else:
                css = 'form-control'
            widget.attrs['class'] = (widget.attrs.get('class', '') + ' ' + css).strip()


class PasienForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Pasien
        fields = [
            'nik', 'nama', 'jenis_kelamin', 'tanggal_lahir',
            'golongan_darah', 'no_hp', 'alamat',
        ]
        widgets = {
            'tanggal_lahir': forms.DateInput(
                attrs={'type': 'date'}, format='%Y-%m-%d'
            ),
            'alamat': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_nik(self):
        nik = self.cleaned_data['nik']
        if not nik.isdigit() or len(nik) != 16:
            raise forms.ValidationError('NIK harus berupa 16 digit angka.')
        return nik


class DokterForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Dokter
        fields = ['nama', 'spesialis', 'no_str', 'no_hp', 'jadwal_praktik', 'aktif']


class RekamMedisForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = RekamMedis
        fields = [
            'pasien', 'dokter', 'tanggal_kunjungan', 'keluhan',
            'tekanan_darah', 'suhu_badan', 'berat_badan',
            'diagnosa', 'tindakan', 'catatan',
        ]
        widgets = {
            'tanggal_kunjungan': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'
            ),
            'keluhan': forms.Textarea(attrs={'rows': 3}),
            'diagnosa': forms.Textarea(attrs={'rows': 3}),
            'tindakan': forms.Textarea(attrs={'rows': 2}),
            'catatan': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tanggal_kunjungan'].input_formats = ['%Y-%m-%dT%H:%M']
        qs = Dokter.objects.filter(aktif=True)
        if self.instance.pk:
            qs = (
                Dokter.objects.filter(aktif=True)
                | Dokter.objects.filter(pk=self.instance.dokter_id)
            )
        self.fields['dokter'].queryset = qs.distinct()


class ResepItemForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ResepItem
        fields = ['nama_obat', 'dosis', 'jumlah', 'aturan_pakai']
        widgets = {
            'jumlah': forms.NumberInput(attrs={'min': 1}),
        }


ResepItemFormSet = inlineformset_factory(
    RekamMedis, ResepItem, form=ResepItemForm,
    extra=3, can_delete=True,
)