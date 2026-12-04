from django.contrib.auth.models import User
from django.db import models


class Poli(models.Model):
    nama_poli = models.CharField(max_length=100)
    kode = models.CharField(max_length=5, unique=True)
    keterangan = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['nama_poli']
        verbose_name_plural = 'Poli'

    def __str__(self):
        return self.nama_poli


class Dokter(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='dokter')
    poli = models.ForeignKey(Poli, on_delete=models.PROTECT, related_name='dokter')
    nama = models.CharField(max_length=100)
    sip = models.CharField('No. SIP', max_length=50, unique=True)
    spesialisasi = models.CharField(max_length=100)
    no_hp = models.CharField(max_length=20, blank=True)

    class Meta:
        ordering = ['nama']
        verbose_name_plural = 'Dokter'

    def __str__(self):
        return self.nama
