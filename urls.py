from django.urls import path

from . import views

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('pasien/', views.PasienListView.as_view(), name='pasien_list'),
    path('pasien/tambah/', views.PasienCreateView.as_view(), name='pasien_create'),
    path('pasien/<int:pk>/', views.PasienDetailView.as_view(), name='pasien_detail'),
    path('pasien/<int:pk>/edit/', views.PasienUpdateView.as_view(), name='pasien_update'),
    path('pasien/<int:pk>/hapus/', views.PasienDeleteView.as_view(), name='pasien_delete'),
    path('dokter/', views.DokterListView.as_view(), name='dokter_list'),
    path('dokter/tambah/', views.DokterCreateView.as_view(), name='dokter_create'),
    path('dokter/<int:pk>/edit/', views.DokterUpdateView.as_view(), name='dokter_update'),
    path('dokter/<int:pk>/hapus/', views.DokterDeleteView.as_view(), name='dokter_delete'),
    path('rekam-medis/', views.RekamMedisListView.as_view(), name='rekam_list'),
    path('rekam-medis/tambah/', views.RekamMedisCreateView.as_view(), name='rekam_create'),
    path('rekam-medis/<int:pk>/', views.RekamMedisDetailView.as_view(), name='rekam_detail'),
    path('rekam-medis/<int:pk>/edit/', views.RekamMedisUpdateView.as_view(), name='rekam_update'),
    path('rekam-medis/<int:pk>/hapus/', views.RekamMedisDeleteView.as_view(), name='rekam_delete'),
]