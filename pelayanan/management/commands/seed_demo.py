from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from master.models import Poli, Dokter
from pasien.models import Pasien
from pelayanan.models import Kunjungan, RekamMedis


class Command(BaseCommand):
    help = 'Mengisi data contoh (fiktif) untuk demo SIMEDIS'

    def handle(self, *args, **options):
        if User.objects.filter(username='admin').exists():
            self.stdout.write('Data demo sudah ada, tidak ada yang ditambahkan.')
            return

        User.objects.create_superuser('admin', '', 'admin123', first_name='Petugas Rekam Medis')

        umum = Poli.objects.create(nama_poli='Poli Umum', kode='UMM', keterangan='Pemeriksaan kesehatan umum')
        gigi = Poli.objects.create(nama_poli='Poli Gigi', kode='GIG', keterangan='Perawatan gigi dan mulut')
        anak = Poli.objects.create(nama_poli='Poli Anak', kode='ANK', keterangan='Kesehatan bayi dan anak')

        daftarDokter = []
        for username, nama, sip, spes, poli in [
            ('dr.andi', 'dr. Andi Pratama', 'SIP-001/2026', 'Dokter Umum', umum),
            ('dr.sinta', 'dr. Sinta Maharani', 'SIP-002/2026', 'Dokter Umum', umum),
            ('drg.budi', 'drg. Budi Santoso', 'SIP-003/2026', 'Dokter Gigi', gigi),
            ('dr.rina', 'dr. Rina Kusuma, Sp.A', 'SIP-004/2026', 'Spesialis Anak', anak),
        ]:
            akun = User.objects.create_user(username, '', 'dokter123', first_name=nama)
            daftarDokter.append(Dokter.objects.create(
                user=akun, poli=poli, nama=nama, sip=sip, spesialisasi=spes, no_hp='0812000000' + sip[6]))

        daftarPasien = []
        for nik, nama, lahir, jk, gol, alergi, alamat in [
            ('3374015506900001', 'Siti Aminah', date(1990, 6, 15), 'P', 'A', 'Amoksisilin', 'Jl. Pemuda No. 10, Semarang'),
            ('3374011203850002', 'Rudi Hartono', date(1985, 3, 12), 'L', 'O', '', 'Jl. Pandanaran No. 22, Semarang'),
            ('3374016809980003', 'Dewi Lestari', date(1998, 9, 28), 'P', 'B', '', 'Jl. Gajahmada No. 5, Semarang'),
            ('3374010101180004', 'Bima Saputra', date(2018, 1, 1), 'L', 'AB', 'Debu', 'Jl. Kaligawe No. 7, Semarang'),
            ('3374012207750005', 'Joko Susilo', date(1975, 7, 22), 'L', '-', '', 'Jl. Majapahit No. 31, Semarang'),
        ]:
            daftarPasien.append(Pasien.objects.create(
                nik=nik, nama=nama, tgl_lahir=lahir, jenis_kelamin=jk, gol_darah=gol, alergi=alergi,
                no_hp='0857' + nik[-8:], alamat=alamat))

        hariIni = timezone.localdate()
        andi, sinta, budi, rina = daftarDokter
        siti, rudi, dewi, bima, joko = daftarPasien

        kunjunganLama = Kunjungan.objects.create(
            pasien=siti, poli=umum, dokter=andi, tanggal=hariIni - timedelta(days=30),
            keluhan_awal='Demam dan batuk', status='selesai')
        RekamMedis.objects.create(
            kunjungan=kunjunganLama, keluhan='Demam 3 hari, batuk berdahak', tensi='120/80', suhu='38.2',
            nadi=92, berat_badan='55', pemeriksaan='Tenggorokan hiperemis', diagnosa='ISPA',
            tindakan='Edukasi istirahat dan minum air putih', resep='Paracetamol 3x500 mg\nAmbroxol 3x30 mg')

        kunjungan2 = Kunjungan.objects.create(
            pasien=rudi, poli=gigi, dokter=budi, tanggal=hariIni - timedelta(days=7),
            keluhan_awal='Gigi geraham nyeri', status='selesai')
        RekamMedis.objects.create(
            kunjungan=kunjungan2, keluhan='Nyeri gigi geraham kanan bawah', tensi='130/85',
            pemeriksaan='Karies profunda gigi 46', diagnosa='Pulpitis gigi 46',
            tindakan='Tumpatan sementara', resep='Asam mefenamat 3x500 mg')

        Kunjungan.objects.create(pasien=siti, poli=umum, dokter=andi, tanggal=hariIni,
                                 keluhan_awal='Kontrol setelah ISPA')
        Kunjungan.objects.create(pasien=joko, poli=umum, dokter=andi, tanggal=hariIni,
                                 keluhan_awal='Pusing dan tengkuk terasa berat')
        Kunjungan.objects.create(pasien=dewi, poli=umum, dokter=sinta, tanggal=hariIni,
                                 keluhan_awal='Mual dan nyeri ulu hati')
        Kunjungan.objects.create(pasien=bima, poli=anak, dokter=rina, tanggal=hariIni,
                                 keluhan_awal='Pilek dan bersin-bersin')

        self.stdout.write(self.style.SUCCESS('Data demo berhasil dibuat.'))
