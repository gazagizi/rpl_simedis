import re
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required
from .models import Pasien


def validasi_pasien(dataPost, pasienId=None):
    errors = []
    nik = dataPost.get('nik', '').strip()
    if not re.fullmatch(r'\d{16}', nik):
        errors.append('NIK harus 16 digit angka.')
    elif Pasien.objects.filter(nik=nik).exclude(id=pasienId).exists():
        errors.append('NIK sudah terdaftar pada pasien lain.')

    for field, label in [('nama', 'Nama'), ('tgl_lahir', 'Tanggal lahir'), ('jenis_kelamin', 'Jenis kelamin'),
                         ('no_hp', 'No. HP'), ('alamat', 'Alamat')]:
        if not dataPost.get(field, '').strip():
            errors.append(f'{label} wajib diisi.')

    if dataPost.get('jenis_kelamin') and dataPost.get('jenis_kelamin') not in ('L', 'P'):
        errors.append('Jenis kelamin tidak valid.')
    if dataPost.get('gol_darah', '-') not in ('A', 'B', 'AB', 'O', '-'):
        errors.append('Golongan darah tidak valid.')

    tglLahir = dataPost.get('tgl_lahir', '').strip()
    if tglLahir:
        try:
            if date.fromisoformat(tglLahir) > date.today():
                errors.append('Tanggal lahir tidak boleh melebihi hari ini.')
        except ValueError:
            errors.append('Format tanggal lahir tidak valid.')
    return errors


def isi_pasien(pasien, dataPost):
    pasien.nik = dataPost.get('nik', '').strip()
    pasien.nama = dataPost.get('nama', '').strip()
    pasien.tgl_lahir = date.fromisoformat(dataPost.get('tgl_lahir').strip())
    pasien.jenis_kelamin = dataPost.get('jenis_kelamin')
    pasien.no_hp = dataPost.get('no_hp', '').strip()
    pasien.alamat = dataPost.get('alamat', '').strip()
    pasien.gol_darah = dataPost.get('gol_darah', '-')
    pasien.alergi = dataPost.get('alergi', '').strip()


@login_required
def pasien_list(request):
    kataKunci = request.GET.get('q', '').strip()
    dataPasien = Pasien.objects.all()
    if kataKunci:
        dataPasien = dataPasien.filter(
            Q(nama__icontains=kataKunci) | Q(no_rm__icontains=kataKunci) | Q(nik__icontains=kataKunci)
        )
    halaman = Paginator(dataPasien, 10).get_page(request.GET.get('page'))
    return render(request, 'pasien/list.html', {'halaman': halaman, 'q': kataKunci})


@admin_required
def pasien_tambah(request):
    data = {}
    if request.method == 'POST':
        data = request.POST
        errors = validasi_pasien(request.POST)
        if not errors:
            pasienBaru = Pasien()
            isi_pasien(pasienBaru, request.POST)
            pasienBaru.save()
            messages.success(request, f'Pasien {pasienBaru.nama} tersimpan dengan No. RM {pasienBaru.no_rm}.')
            return redirect('pasien_detail', id=pasienBaru.id)
        for e in errors:
            messages.error(request, e)
    return render(request, 'pasien/form.html', {'judul': 'Tambah Pasien', 'data': data})


@admin_required
def pasien_edit(request, id):
    dataPasien = get_object_or_404(Pasien, id=id)
    data = {
        'nik': dataPasien.nik, 'nama': dataPasien.nama, 'tgl_lahir': dataPasien.tgl_lahir.isoformat(),
        'jenis_kelamin': dataPasien.jenis_kelamin, 'no_hp': dataPasien.no_hp, 'alamat': dataPasien.alamat,
        'gol_darah': dataPasien.gol_darah, 'alergi': dataPasien.alergi,
    }
    if request.method == 'POST':
        data = request.POST
        errors = validasi_pasien(request.POST, dataPasien.id)
        if not errors:
            isi_pasien(dataPasien, request.POST)
            dataPasien.save()
            messages.success(request, 'Data pasien berhasil diubah.')
            return redirect('pasien_detail', id=dataPasien.id)
        for e in errors:
            messages.error(request, e)
    return render(request, 'pasien/form.html', {'judul': 'Edit Pasien', 'data': data, 'pasien': dataPasien})


@login_required
def pasien_detail(request, id):
    dataPasien = get_object_or_404(Pasien, id=id)
    riwayat = dataPasien.kunjungan.select_related('poli', 'dokter').order_by('-tanggal', '-dibuat_pada')
    return render(request, 'pasien/detail.html', {'pasien': dataPasien, 'riwayat': riwayat})


@admin_required
def pasien_hapus(request, id):
    dataPasien = get_object_or_404(Pasien, id=id)
    if request.method == 'POST':
        try:
            dataPasien.delete()
            messages.success(request, 'Data pasien berhasil dihapus.')
            return redirect('pasien_list')
        except ProtectedError:
            messages.error(request, 'Pasien tidak bisa dihapus karena sudah memiliki riwayat kunjungan.')
            return redirect('pasien_detail', id=dataPasien.id)
    return render(request, 'hapus.html', {
        'judul': 'Hapus Pasien', 'objek': dataPasien, 'batal_url': 'pasien_list',
    })
