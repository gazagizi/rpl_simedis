from django.urls import path
from . import views

urlpatterns = [
    path('', views.pasien_list, name='pasien_list'),
    path('tambah/', views.pasien_tambah, name='pasien_tambah'),
    path('<int:id>/', views.pasien_detail, name='pasien_detail'),
    path('<int:id>/edit/', views.pasien_edit, name='pasien_edit'),
    path('<int:id>/hapus/', views.pasien_hapus, name='pasien_hapus'),
]
