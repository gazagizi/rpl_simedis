from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('kunjungan/', views.kunjungan_list, name='kunjungan_list'),
    path('kunjungan/tambah/', views.kunjungan_tambah, name='kunjungan_tambah'),
    path('kunjungan/<int:id>/edit/', views.kunjungan_edit, name='kunjungan_edit'),
    path('kunjungan/<int:id>/hapus/', views.kunjungan_hapus, name='kunjungan_hapus'),
    path('kunjungan/<int:id>/periksa/', views.periksa, name='periksa'),
    path('kunjungan/<int:id>/rekam-medis/', views.rekam_detail, name='rekam_detail'),
]
