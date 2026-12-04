from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from master.models import Poli, Dokter
from pasien.models import Pasien
from .models import Kunjungan, RekamMedis


class PelayananTest(TestCase):
    def setUp(self):
        User.objects.create_user('admin', '', 'admin123', is_staff=True)
        self.umum = Poli.objects.create(nama_poli='Poli Umum', kode='UMM')
        self.gigi = Poli.objects.create(nama_poli='Poli Gigi', kode='GIG')
        self.andi = Dokter.objects.create(user=User.objects.create_user('dr.andi', '', 'dokter123'),
                                          poli=self.umum, nama='dr. Andi', sip='SIP-1', spesialisasi='Umum')
        self.budi = Dokter.objects.create(user=User.objects.create_user('drg.budi', '', 'dokter123'),
                                          poli=self.gigi, nama='drg. Budi', sip='SIP-2', spesialisasi='Gigi')
        self.pasien = Pasien.objects.create(nik='3374015506900001', nama='Siti', tgl_lahir=date(1990, 1, 1),
                                            jenis_kelamin='P', no_hp='0857', alamat='Semarang')
        self.kunjungan = Kunjungan.objects.create(pasien=self.pasien, poli=self.umum, dokter=self.andi,
                                                  tanggal=date.today(), keluhan_awal='Demam')

    def data_kunjungan(self, dokter):
        return {'pasien': self.pasien.id, 'poli': self.umum.id, 'dokter': dokter.id,
                'tanggal': date.today().isoformat(), 'keluhan_awal': 'Batuk'}

    def test_daftar_kunjungan(self):
        self.client.login(username='admin', password='admin123')
        self.client.post(reverse('kunjungan_tambah'), self.data_kunjungan(self.andi))
        self.assertEqual(Kunjungan.objects.count(), 2)

    def test_dokter_di_luar_poli_ditolak(self):
        self.client.login(username='admin', password='admin123')
        self.client.post(reverse('kunjungan_tambah'), self.data_kunjungan(self.budi))
        self.assertEqual(Kunjungan.objects.count(), 1)

    def test_dokter_mengisi_rekam_medis(self):
        self.client.login(username='dr.andi', password='dokter123')
        self.client.get(reverse('periksa', args=[self.kunjungan.id]))
        self.kunjungan.refresh_from_db()
        self.assertEqual(self.kunjungan.status, 'diperiksa')
        self.client.post(reverse('periksa', args=[self.kunjungan.id]), {
            'keluhan': 'Demam 2 hari', 'diagnosa': 'Febris', 'suhu': '38,5', 'nadi': '90'})
        self.kunjungan.refresh_from_db()
        self.assertEqual(self.kunjungan.status, 'selesai')
        self.assertEqual(RekamMedis.objects.get().diagnosa, 'Febris')

    def test_dokter_lain_tidak_bisa_mengisi(self):
        self.client.login(username='drg.budi', password='dokter123')
        self.client.post(reverse('periksa', args=[self.kunjungan.id]), {'keluhan': 'x', 'diagnosa': 'y'})
        self.assertEqual(RekamMedis.objects.count(), 0)

    def test_admin_tidak_bisa_mengisi_rekam_medis(self):
        self.client.login(username='admin', password='admin123')
        self.client.post(reverse('periksa', args=[self.kunjungan.id]), {'keluhan': 'x', 'diagnosa': 'y'})
        self.assertEqual(RekamMedis.objects.count(), 0)

    def test_dokter_hanya_melihat_kunjungannya(self):
        self.client.login(username='drg.budi', password='dokter123')
        respon = self.client.get(reverse('kunjungan_list'))
        self.assertNotContains(respon, 'Siti')

    def test_riwayat_pasien_tampil(self):
        RekamMedis.objects.create(kunjungan=self.kunjungan, keluhan='Demam', diagnosa='ISPA')
        self.client.login(username='admin', password='admin123')
        respon = self.client.get(reverse('pasien_detail', args=[self.pasien.id]))
        self.assertContains(respon, 'ISPA')

    def test_dashboard_tampil(self):
        self.client.login(username='admin', password='admin123')
        respon = self.client.get(reverse('dashboard'))
        self.assertContains(respon, 'Dashboard')

    def test_crud_poli_dan_dokter(self):
        self.client.login(username='admin', password='admin123')
        self.client.post(reverse('poli_tambah'), {'nama_poli': 'Poli Mata', 'kode': 'mta'})
        poliMata = Poli.objects.get(kode='MTA')
        self.client.post(reverse('dokter_tambah'), {
            'nama': 'dr. Maya', 'sip': 'SIP-9', 'spesialisasi': 'Mata', 'poli': poliMata.id,
            'username': 'dr.maya', 'password': 'dokter123'})
        self.assertTrue(self.client.login(username='dr.maya', password='dokter123'))
        self.client.login(username='admin', password='admin123')
        self.client.post(reverse('poli_hapus', args=[poliMata.id]))
        self.assertTrue(Poli.objects.filter(id=poliMata.id).exists())
