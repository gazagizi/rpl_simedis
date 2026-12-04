from datetime import date

from django.db import models


class Pasien(models.Model):
    JENIS_KELAMIN = [('L', 'Laki-laki'), ('P', 'Perempuan')]
    GOL_DARAH = [('A', 'A'), ('B', 'B'), ('AB', 'AB'), ('O', 'O'), ('-', 'Belum diketahui')]

    no_rm = models.CharField('No. RM', max_length=12, unique=True, null=True, editable=False)
    nik = models.CharField('NIK', max_length=16, unique=True)
    nama = models.CharField(max_length=100)
    tgl_lahir = models.DateField('Tanggal lahir')
    jenis_kelamin = models.CharField(max_length=1, choices=JENIS_KELAMIN)
    no_hp = models.CharField('No. HP', max_length=20)
    alamat = models.CharField(max_length=255)
    gol_darah = models.CharField('Golongan darah', max_length=2, choices=GOL_DARAH, default='-')
    alergi = models.CharField(max_length=255, blank=True)
    dibuat_pada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-dibuat_pada']
        verbose_name_plural = 'Pasien'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # No. RM dibuat sekali dari id, contoh RM-000001
        if not self.no_rm:
            self.no_rm = f'RM-{self.id:06d}'
            super().save(update_fields=['no_rm'])

    @property
    def umur(self):
        hariIni = date.today()
        lahir = self.tgl_lahir
        return hariIni.year - lahir.year - ((hariIni.month, hariIni.day) < (lahir.month, lahir.day))

    def __str__(self):
        return f'{self.no_rm} - {self.nama}'
