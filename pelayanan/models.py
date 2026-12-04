from django.db import models

from master.models import Poli, Dokter
from pasien.models import Pasien


class Kunjungan(models.Model):
    STATUS = [
        ('menunggu', 'Menunggu'),
        ('diperiksa', 'Diperiksa'),
        ('selesai', 'Selesai'),
        ('batal', 'Batal'),
    ]

    pasien = models.ForeignKey(Pasien, on_delete=models.PROTECT, related_name='kunjungan')
    poli = models.ForeignKey(Poli, on_delete=models.PROTECT, related_name='kunjungan')
    dokter = models.ForeignKey(Dokter, on_delete=models.PROTECT, related_name='kunjungan')
    tanggal = models.DateField()
    keluhan_awal = models.CharField(max_length=255)
    status = models.CharField(max_length=10, choices=STATUS, default='menunggu')
    dibuat_pada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-tanggal', '-dibuat_pada']
        verbose_name_plural = 'Kunjungan'

    def __str__(self):
        return f'{self.pasien.nama} - {self.poli} ({self.tanggal})'


class RekamMedis(models.Model):
    kunjungan = models.OneToOneField(Kunjungan, on_delete=models.CASCADE, related_name='rekam_medis')
    # S - Subjective
    keluhan = models.TextField()
    # O - Objective
    tensi = models.CharField(max_length=10, blank=True)
    suhu = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    nadi = models.PositiveSmallIntegerField(null=True, blank=True)
    berat_badan = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    pemeriksaan = models.TextField(blank=True)
    # A - Assessment
    diagnosa = models.CharField(max_length=255)
    # P - Plan
    tindakan = models.TextField(blank=True)
    resep = models.TextField(blank=True)
    catatan = models.TextField(blank=True)
    dibuat_pada = models.DateTimeField(auto_now_add=True)
    diubah_pada = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Rekam Medis'

    def __str__(self):
        return f'Rekam medis {self.kunjungan}'
