from datetime import date
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import admin_required, get_dokter
from master.models import Poli, Dokter
from pasien.models import Pasien
from .models import Kunjungan, RekamMedis


def ambil_objek(model, nilai):
    if nilai and str(nilai).isdigit():
        return model.objects.filter(id=int(nilai)).first()
    return None


def ke_desimal(nilai):
    try:
        return Decimal(nilai.replace(',', '.')) if nilai.strip() else None
    except InvalidOperation:
        return 'salah'


def kunjungan_milik(user):
    # admin melihat semua kunjungan, dokter hanya kunjungan yang ditujukan kepadanya
    dataKunjungan = Kunjungan.objects.select_related('pasien', 'poli', 'dokter')
    if user.is_staff:
        return dataKunjungan
    dokter = get_dokter(user)
    return dataKunjungan.filter(dokter=dokter) if dokter else dataKunjungan.none()


@login_required
def dashboard(request):
    hariIni = timezone.localdate()
    dataKunjungan = kunjungan_milik(request.user)
    kunjunganHariIni = dataKunjungan.filter(tanggal=hariIni)
    konteks = {
        'hari_ini': hariIni,
        'total_pasien': Pasien.objects.count(),
        'total_dokter': Dokter.objects.count(),
        'kunjungan_hari_ini': kunjunganHariIni.count(),
        'menunggu': kunjunganHariIni.filter(status__in=['menunggu', 'diperiksa']).count(),
        'selesai': kunjunganHariIni.filter(status='selesai').count(),
        'kunjungan_terbaru': dataKunjungan[:8],
        'dokter': get_dokter(request.user),
    }
    return render(request, 'pelayanan/dashboard.html', konteks)


@login_required
def kunjungan_list(request):
    dataKunjungan = kunjungan_milik(request.user)
    filterTanggal = request.GET.get('tanggal', '')
    filterStatus = request.GET.get('status', '')
    if filterTanggal:
        try:
            dataKunjungan = dataKunjungan.filter(tanggal=date.fromisoformat(filterTanggal))
        except ValueError:
            filterTanggal = ''
    if filterStatus in dict(Kunjungan.STATUS):
        dataKunjungan = dataKunjungan.filter(status=filterStatus)
    return render(request, 'pelayanan/kunjungan_list.html', {
        'daftar_kunjungan': dataKunjungan, 'tanggal': filterTanggal, 'status': filterStatus,
        'pilihan_status': Kunjungan.STATUS,
    })


def validasi_kunjungan(dataPost, cekStatus=False):
    errors = []
    pasien = ambil_objek(Pasien, dataPost.get('pasien'))
    poli = ambil_objek(Poli, dataPost.get('poli'))
    dokter = ambil_objek(Dokter, dataPost.get('dokter'))
    if not pasien:
        errors.append('Pasien wajib dipilih.')
    if not poli:
        errors.append('Poli wajib dipilih.')
    if not dokter:
        errors.append('Dokter wajib dipilih.')
    if poli and dokter and dokter.poli_id != poli.id:
        errors.append(f'{dokter.nama} tidak bertugas di {poli.nama_poli}.')
    if not dataPost.get('keluhan_awal', '').strip():
        errors.append('Keluhan awal wajib diisi.')
    try:
        date.fromisoformat(dataPost.get('tanggal', ''))
    except ValueError:
        errors.append('Tanggal kunjungan tidak valid.')
    if cekStatus and dataPost.get('status') not in dict(Kunjungan.STATUS):
        errors.append('Status tidak valid.')
    return errors


def isi_kunjungan(kunjungan, dataPost):
    kunjungan.pasien_id = int(dataPost['pasien'])
    kunjungan.poli_id = int(dataPost['poli'])
    kunjungan.dokter_id = int(dataPost['dokter'])
    kunjungan.tanggal = date.fromisoformat(dataPost['tanggal'])
    kunjungan.keluhan_awal = dataPost['keluhan_awal'].strip()
    if dataPost.get('status'):
        kunjungan.status = dataPost['status']


def konteks_form_kunjungan(judul, data, modeEdit=False):
    return {
        'judul': judul, 'data': data, 'mode_edit': modeEdit,
        'daftar_pasien': Pasien.objects.order_by('nama'),
        'daftar_poli': Poli.objects.all(),
        'daftar_dokter': Dokter.objects.select_related('poli'),
        'pilihan_status': Kunjungan.STATUS,
    }


@admin_required
def kunjungan_tambah(request):
    data = {'tanggal': timezone.localdate().isoformat(), 'pasien': request.GET.get('pasien', '')}
    if request.method == 'POST':
        data = request.POST
        errors = validasi_kunjungan(request.POST)
        if not errors:
            kunjunganBaru = Kunjungan()
            isi_kunjungan(kunjunganBaru, request.POST)
            kunjunganBaru.save()
            messages.success(request, 'Kunjungan berhasil didaftarkan.')
            return redirect('kunjungan_list')
        for e in errors:
            messages.error(request, e)
    return render(request, 'pelayanan/kunjungan_form.html', konteks_form_kunjungan('Daftarkan Kunjungan', data))


@admin_required
def kunjungan_edit(request, id):
    dataKunjungan = get_object_or_404(Kunjungan, id=id)
    data = {
        'pasien': str(dataKunjungan.pasien_id), 'poli': str(dataKunjungan.poli_id),
        'dokter': str(dataKunjungan.dokter_id), 'tanggal': dataKunjungan.tanggal.isoformat(),
        'keluhan_awal': dataKunjungan.keluhan_awal, 'status': dataKunjungan.status,
    }
    if request.method == 'POST':
        data = request.POST
        errors = validasi_kunjungan(request.POST, cekStatus=True)
        if not errors:
            isi_kunjungan(dataKunjungan, request.POST)
            dataKunjungan.save()
            messages.success(request, 'Data kunjungan berhasil diubah.')
            return redirect('kunjungan_list')
        for e in errors:
            messages.error(request, e)
    return render(request, 'pelayanan/kunjungan_form.html', konteks_form_kunjungan('Edit Kunjungan', data, True))


@admin_required
def kunjungan_hapus(request, id):
    dataKunjungan = get_object_or_404(Kunjungan, id=id)
    if request.method == 'POST':
        if hasattr(dataKunjungan, 'rekam_medis'):
            messages.error(request, 'Kunjungan yang sudah memiliki rekam medis tidak bisa dihapus.')
        else:
            dataKunjungan.delete()
            messages.success(request, 'Data kunjungan berhasil dihapus.')
        return redirect('kunjungan_list')
    return render(request, 'hapus.html', {
        'judul': 'Hapus Kunjungan', 'objek': dataKunjungan, 'batal_url': 'kunjungan_list',
    })


@login_required
def periksa(request, id):
    dataKunjungan = get_object_or_404(Kunjungan.objects.select_related('pasien', 'poli', 'dokter'), id=id)
    dokter = get_dokter(request.user)
    if not dokter or dataKunjungan.dokter_id != dokter.id:
        messages.error(request, 'Rekam medis hanya bisa diisi oleh dokter yang menangani kunjungan ini.')
        return redirect('kunjungan_list')
    if dataKunjungan.status == 'batal':
        messages.error(request, 'Kunjungan ini sudah dibatalkan.')
        return redirect('kunjungan_list')

    rekam = getattr(dataKunjungan, 'rekam_medis', None)
    data = {}
    if rekam:
        data = {
            'keluhan': rekam.keluhan, 'tensi': rekam.tensi, 'suhu': rekam.suhu or '', 'nadi': rekam.nadi or '',
            'berat_badan': rekam.berat_badan or '', 'pemeriksaan': rekam.pemeriksaan, 'diagnosa': rekam.diagnosa,
            'tindakan': rekam.tindakan, 'resep': rekam.resep, 'catatan': rekam.catatan,
        }
    else:
        data = {'keluhan': dataKunjungan.keluhan_awal}

    if request.method == 'POST':
        data = request.POST
        errors = []
        if not request.POST.get('keluhan', '').strip():
            errors.append('Keluhan (S) wajib diisi.')
        if not request.POST.get('diagnosa', '').strip():
            errors.append('Diagnosa (A) wajib diisi.')
        suhu = ke_desimal(request.POST.get('suhu', ''))
        beratBadan = ke_desimal(request.POST.get('berat_badan', ''))
        nadi = request.POST.get('nadi', '').strip()
        if suhu == 'salah' or beratBadan == 'salah' or (nadi and not nadi.isdigit()):
            errors.append('Suhu, nadi, dan berat badan harus berupa angka.')

        if not errors:
            rekam = rekam or RekamMedis(kunjungan=dataKunjungan)
            rekam.keluhan = request.POST['keluhan'].strip()
            rekam.tensi = request.POST.get('tensi', '').strip()
            rekam.suhu = suhu
            rekam.nadi = int(nadi) if nadi else None
            rekam.berat_badan = beratBadan
            rekam.pemeriksaan = request.POST.get('pemeriksaan', '').strip()
            rekam.diagnosa = request.POST['diagnosa'].strip()
            rekam.tindakan = request.POST.get('tindakan', '').strip()
            rekam.resep = request.POST.get('resep', '').strip()
            rekam.catatan = request.POST.get('catatan', '').strip()
            rekam.save()
            dataKunjungan.status = 'selesai'
            dataKunjungan.save()
            messages.success(request, 'Rekam medis berhasil disimpan.')
            return redirect('rekam_detail', id=dataKunjungan.id)
        for e in errors:
            messages.error(request, e)
    elif dataKunjungan.status == 'menunggu':
        dataKunjungan.status = 'diperiksa'
        dataKunjungan.save()

    riwayat = RekamMedis.objects.filter(kunjungan__pasien=dataKunjungan.pasien) \
        .exclude(kunjungan=dataKunjungan).select_related('kunjungan__dokter').order_by('-kunjungan__tanggal')[:5]
    return render(request, 'pelayanan/periksa.html', {
        'kunjungan': dataKunjungan, 'data': data, 'riwayat': riwayat,
    })


@login_required
def rekam_detail(request, id):
    dataKunjungan = get_object_or_404(Kunjungan.objects.select_related('pasien', 'poli', 'dokter'), id=id)
    rekam = getattr(dataKunjungan, 'rekam_medis', None)
    if not rekam:
        messages.error(request, 'Kunjungan ini belum memiliki rekam medis.')
        return redirect('kunjungan_list')
    return render(request, 'pelayanan/rekam_detail.html', {'kunjungan': dataKunjungan, 'rekam': rekam})
