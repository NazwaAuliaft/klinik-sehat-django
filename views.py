from datetime import datetime, time, timedelta

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db import transaction
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView,
)

from .forms import DokterForm, PasienForm, RekamMedisForm, ResepItemFormSet
from .models import Dokter, Pasien, RekamMedis


class SearchMixin:
    """Pencarian sederhana lewat parameter ?q= dan paginasi 10 baris."""

    search_fields = []
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get('q', '').strip()
        if q:
            cond = Q()
            for field in self.search_fields:
                cond |= Q(**{f'{field}__icontains': q})
            qs = qs.filter(cond)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['q'] = self.request.GET.get('q', '').strip()
        return ctx


class SafeDeleteMixin:
    """Hapus data; jika data masih dipakai (ProtectedError) tampilkan pesan error."""

    template_name = 'klinik/confirm_delete.html'
    success_message = 'Data berhasil dihapus.'

    def post(self, request, *args, **kwargs):
        try:
            response = super().post(request, *args, **kwargs)
        except ProtectedError:
            messages.error(
                request,
                'Data tidak dapat dihapus karena sudah dipakai pada rekam medis.',
            )
            return redirect(self.success_url)
        messages.success(request, self.success_message)
        return response


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'klinik/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        awal = timezone.make_aware(datetime.combine(timezone.localdate(), time.min))
        akhir = awal + timedelta(days=1)

        ctx['total_pasien'] = Pasien.objects.count()
        ctx['total_dokter'] = Dokter.objects.filter(aktif=True).count()
        ctx['total_rekam'] = RekamMedis.objects.count()
        ctx['kunjungan_hari_ini'] = RekamMedis.objects.filter(
            tanggal_kunjungan__gte=awal, tanggal_kunjungan__lt=akhir
        ).count()
        ctx['rekam_terbaru'] = RekamMedis.objects.select_related('pasien', 'dokter')[:5]
        return ctx


class PasienListView(LoginRequiredMixin, SearchMixin, ListView):
    model = Pasien
    template_name = 'klinik/pasien_list.html'
    search_fields = ['no_rm', 'nama', 'nik']


class PasienDetailView(LoginRequiredMixin, DetailView):
    model = Pasien
    template_name = 'klinik/pasien_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['riwayat'] = self.object.rekam_medis.select_related('dokter')
        return ctx


class PasienCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Pasien
    form_class = PasienForm
    template_name = 'klinik/form_master.html'
    success_url = reverse_lazy('pasien_list')
    success_message = 'Data pasien berhasil ditambahkan.'
    judul = 'Tambah Pasien'


class PasienUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Pasien
    form_class = PasienForm
    template_name = 'klinik/form_master.html'
    success_url = reverse_lazy('pasien_list')
    success_message = 'Data pasien berhasil diperbarui.'
    judul = 'Edit Pasien'


class PasienDeleteView(LoginRequiredMixin, SafeDeleteMixin, DeleteView):
    model = Pasien
    success_url = reverse_lazy('pasien_list')
    success_message = 'Data pasien berhasil dihapus.'


class DokterListView(LoginRequiredMixin, SearchMixin, ListView):
    model = Dokter
    template_name = 'klinik/dokter_list.html'
    search_fields = ['kode', 'nama', 'spesialis']


class DokterCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Dokter
    form_class = DokterForm
    template_name = 'klinik/form_master.html'
    success_url = reverse_lazy('dokter_list')
    success_message = 'Data dokter berhasil ditambahkan.'
    judul = 'Tambah Dokter'


class DokterUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Dokter
    form_class = DokterForm
    template_name = 'klinik/form_master.html'
    success_url = reverse_lazy('dokter_list')
    success_message = 'Data dokter berhasil diperbarui.'
    judul = 'Edit Dokter'


class DokterDeleteView(LoginRequiredMixin, SafeDeleteMixin, DeleteView):
    model = Dokter
    success_url = reverse_lazy('dokter_list')
    success_message = 'Data dokter berhasil dihapus.'


class RekamMedisListView(LoginRequiredMixin, SearchMixin, ListView):
    model = RekamMedis
    queryset = RekamMedis.objects.select_related('pasien', 'dokter')
    template_name = 'klinik/rekam_list.html'
    search_fields = ['pasien__nama', 'pasien__no_rm', 'dokter__nama', 'diagnosa']


class RekamMedisDetailView(LoginRequiredMixin, DetailView):
    model = RekamMedis
    queryset = RekamMedis.objects.select_related('pasien', 'dokter')
    template_name = 'klinik/rekam_detail.html'


class RekamMedisFormMixin:
    """Logika bersama untuk tambah dan edit: form induk + formset resep."""

    model = RekamMedis
    form_class = RekamMedisForm
    template_name = 'klinik/rekam_form.html'
    success_url = reverse_lazy('rekam_list')

    def get_formset(self):
        if self.request.method == 'POST':
            return ResepItemFormSet(self.request.POST, instance=self.object)
        return ResepItemFormSet(instance=self.object)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if 'formset' not in kwargs:
            ctx['formset'] = self.get_formset()
        return ctx

    def form_valid(self, form):
        formset = self.get_formset()
        if formset.is_valid():
            with transaction.atomic():
                self.object = form.save()
                formset.instance = self.object
                formset.save()
            messages.success(self.request, self.success_message)
            return redirect(self.success_url)
        return self.render_to_response(
            self.get_context_data(form=form, formset=formset)
        )


class RekamMedisCreateView(LoginRequiredMixin, RekamMedisFormMixin, CreateView):
    success_message = 'Rekam medis dan resep berhasil disimpan.'
    judul = 'Tambah Rekam Medis'

    def get_initial(self):
        initial = super().get_initial()
        pasien_id = self.request.GET.get('pasien')
        if pasien_id:
            initial['pasien'] = pasien_id
        return initial


class RekamMedisUpdateView(LoginRequiredMixin, RekamMedisFormMixin, UpdateView):
    success_message = 'Rekam medis dan resep berhasil diperbarui.'
    judul = 'Edit Rekam Medis'


class RekamMedisDeleteView(LoginRequiredMixin, SafeDeleteMixin, DeleteView):
    model = RekamMedis
    success_url = reverse_lazy('rekam_list')
    success_message = 'Rekam medis berhasil dihapus.'