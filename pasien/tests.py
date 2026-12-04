from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from master.models import Poli, Dokter
from pelayanan.models import Kunjungan
from .models import Pasien

DATA_PASIEN = {
    'nik': '3374015506900001', 'nama': 'Siti Aminah', 'tgl_lahir': '1990-06-15', 'jenis_kelamin': 'P',
    'no_hp': '085711110001', 'alamat': 'Semarang', 'gol_darah': 'A', 'alergi': '',
}


class PasienTest(TestCase):
    def setUp(self):
        User.objects.create_user('admin', '', 'admin123', is_staff=True)
        akunDokter = User.objects.create_user('dr.andi', '', 'dokter123')
        self.poli = Poli.objects.create(nama_poli='Poli Umum', kode='UMM')
        self.dokter = Dokter.objects.create(user=akunDokter, poli=self.poli, nama='dr. Andi',
                                            sip='SIP-1', spesialisasi='Umum')
        self.client.login(username='admin', password='admin123')

    def test_no_rm_otomatis(self):
        self.client.post(reverse('pasien_tambah'), DATA_PASIEN)
        pasien = Pasien.objects.get(nik=DATA_PASIEN['nik'])
        self.assertEqual(pasien.no_rm, f'RM-{pasien.id:06d}')

    def test_nik_tidak_valid_ditolak(self):
        self.client.post(reverse('pasien_tambah'), {**DATA_PASIEN, 'nik': '123'})
        self.assertEqual(Pasien.objects.count(), 0)

    def test_nik_ganda_ditolak(self):
        self.client.post(reverse('pasien_tambah'), DATA_PASIEN)
        self.client.post(reverse('pasien_tambah'), {**DATA_PASIEN, 'nama': 'Orang Lain'})
        self.assertEqual(Pasien.objects.count(), 1)

    def test_edit_dan_hapus_pasien(self):
        self.client.post(reverse('pasien_tambah'), DATA_PASIEN)
        pasien = Pasien.objects.get()
        self.client.post(reverse('pasien_edit', args=[pasien.id]), {**DATA_PASIEN, 'nama': 'Siti Baru'})
        pasien.refresh_from_db()
        self.assertEqual(pasien.nama, 'Siti Baru')
        self.client.post(reverse('pasien_hapus', args=[pasien.id]))
        self.assertEqual(Pasien.objects.count(), 0)

    def test_hapus_pasien_yang_punya_kunjungan_ditolak(self):
        self.client.post(reverse('pasien_tambah'), DATA_PASIEN)
        pasien = Pasien.objects.get()
        Kunjungan.objects.create(pasien=pasien, poli=self.poli, dokter=self.dokter,
                                 tanggal=date.today(), keluhan_awal='Demam')
        self.client.post(reverse('pasien_hapus', args=[pasien.id]))
        self.assertEqual(Pasien.objects.count(), 1)

    def test_pencarian(self):
        self.client.post(reverse('pasien_tambah'), DATA_PASIEN)
        respon = self.client.get(reverse('pasien_list'), {'q': 'siti'})
        self.assertContains(respon, 'Siti Aminah')

    def test_dokter_tidak_bisa_tambah_pasien(self):
        self.client.logout()
        self.client.login(username='dr.andi', password='dokter123')
        self.client.post(reverse('pasien_tambah'), DATA_PASIEN)
        self.assertEqual(Pasien.objects.count(), 0)
