from django.urls import path
from . import views

urlpatterns = [
    path('poli/', views.poli_list, name='poli_list'),
    path('poli/tambah/', views.poli_tambah, name='poli_tambah'),
    path('poli/<int:id>/edit/', views.poli_edit, name='poli_edit'),
    path('poli/<int:id>/hapus/', views.poli_hapus, name='poli_hapus'),
    path('dokter/', views.dokter_list, name='dokter_list'),
    path('dokter/tambah/', views.dokter_tambah, name='dokter_tambah'),
    path('dokter/<int:id>/edit/', views.dokter_edit, name='dokter_edit'),
    path('dokter/<int:id>/hapus/', views.dokter_hapus, name='dokter_hapus'),
]
