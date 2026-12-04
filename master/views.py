from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required
from .models import Poli, Dokter


# ---------- POLI ----------

def validasi_poli(dataPost, poliId=None):
    errors = []
    if not dataPost.get('nama_poli', '').strip():
        errors.append('Nama poli wajib diisi.')
    kode = dataPost.get('kode', '').strip().upper()
    if not kode:
        errors.append('Kode poli wajib diisi.')
    elif Poli.objects.filter(kode=kode).exclude(id=poliId).exists():
        errors.append('Kode poli sudah dipakai.')
    return errors


def isi_poli(poli, dataPost):
    poli.nama_poli = dataPost.get('nama_poli', '').strip()
    poli.kode = dataPost.get('kode', '').strip().upper()
    poli.keterangan = dataPost.get('keterangan', '').strip()


@admin_required
def poli_list(request):
    dataPoli = Poli.objects.all()
    return render(request, 'master/poli_list.html', {'daftar_poli': dataPoli})


@admin_required
def poli_tambah(request):
    data = {}
    if request.method == 'POST':
        data = request.POST
        errors = validasi_poli(request.POST)
        if not errors:
            poliBaru = Poli()
            isi_poli(poliBaru, request.POST)
            poliBaru.save()
            messages.success(request, 'Data poli berhasil ditambahkan.')
            return redirect('poli_list')
        for e in errors:
            messages.error(request, e)
    return render(request, 'master/poli_form.html', {'judul': 'Tambah Poli', 'data': data})


@admin_required
def poli_edit(request, id):
    dataPoli = get_object_or_404(Poli, id=id)
    data = {'nama_poli': dataPoli.nama_poli, 'kode': dataPoli.kode, 'keterangan': dataPoli.keterangan}
    if request.method == 'POST':
        data = request.POST
        errors = validasi_poli(request.POST, dataPoli.id)
        if not errors:
            isi_poli(dataPoli, request.POST)
            dataPoli.save()
            messages.success(request, 'Data poli berhasil diubah.')
            return redirect('poli_list')
        for e in errors:
            messages.error(request, e)
    return render(request, 'master/poli_form.html', {'judul': 'Edit Poli', 'data': data})


@admin_required
def poli_hapus(request, id):
    dataPoli = get_object_or_404(Poli, id=id)
    if request.method == 'POST':
        try:
            dataPoli.delete()
            messages.success(request, 'Data poli berhasil dihapus.')
        except ProtectedError:
            messages.error(request, 'Poli tidak bisa dihapus karena masih dipakai oleh dokter atau kunjungan.')
        return redirect('poli_list')
    return render(request, 'hapus.html', {
        'judul': 'Hapus Poli', 'objek': dataPoli, 'batal_url': 'poli_list',
    })


# ---------- DOKTER ----------

def validasi_dokter(dataPost, dokter=None):
    errors = []
    for field, label in [('nama', 'Nama dokter'), ('sip', 'No. SIP'), ('spesialisasi', 'Spesialisasi'),
                         ('poli', 'Poli'), ('username', 'Username')]:
        if not dataPost.get(field, '').strip():
            errors.append(f'{label} wajib diisi.')

    poliId = dataPost.get('poli', '')
    if poliId and not (poliId.isdigit() and Poli.objects.filter(id=poliId).exists()):
        errors.append('Poli tidak ditemukan.')

    sip = dataPost.get('sip', '').strip()
    if sip and Dokter.objects.filter(sip=sip).exclude(id=dokter.id if dokter else None).exists():
        errors.append('No. SIP sudah terdaftar.')

    username = dataPost.get('username', '').strip()
    userLain = User.objects.filter(username=username)
    if dokter:
        userLain = userLain.exclude(id=dokter.user_id)
    if username and userLain.exists():
        errors.append('Username sudah dipakai.')

    password = dataPost.get('password', '')
    if dokter is None and len(password) < 6:
        errors.append('Password minimal 6 karakter.')
    if dokter is not None and password and len(password) < 6:
        errors.append('Password baru minimal 6 karakter.')
    return errors


def isi_dokter(dokter, dataPost):
    dokter.nama = dataPost.get('nama', '').strip()
    dokter.sip = dataPost.get('sip', '').strip()
    dokter.spesialisasi = dataPost.get('spesialisasi', '').strip()
    dokter.no_hp = dataPost.get('no_hp', '').strip()
    dokter.poli_id = int(dataPost.get('poli'))


@admin_required
def dokter_list(request):
    dataDokter = Dokter.objects.select_related('poli', 'user')
    return render(request, 'master/dokter_list.html', {'daftar_dokter': dataDokter})


@admin_required
def dokter_tambah(request):
    data = {}
    if request.method == 'POST':
        data = request.POST
        errors = validasi_dokter(request.POST)
        if not errors:
            akunBaru = User.objects.create_user(
                username=request.POST['username'].strip(),
                password=request.POST['password'],
                first_name=request.POST['nama'].strip()[:150],
            )
            dokterBaru = Dokter(user=akunBaru)
            isi_dokter(dokterBaru, request.POST)
            dokterBaru.save()
            messages.success(request, 'Data dokter dan akun login berhasil dibuat.')
            return redirect('dokter_list')
        for e in errors:
            messages.error(request, e)
    return render(request, 'master/dokter_form.html', {
        'judul': 'Tambah Dokter', 'data': data, 'daftar_poli': Poli.objects.all(), 'mode_edit': False,
    })


@admin_required
def dokter_edit(request, id):
    dataDokter = get_object_or_404(Dokter, id=id)
    data = {
        'nama': dataDokter.nama, 'sip': dataDokter.sip, 'spesialisasi': dataDokter.spesialisasi,
        'no_hp': dataDokter.no_hp, 'poli': str(dataDokter.poli_id), 'username': dataDokter.user.username,
    }
    if request.method == 'POST':
        data = request.POST
        errors = validasi_dokter(request.POST, dataDokter)
        if not errors:
            isi_dokter(dataDokter, request.POST)
            dataDokter.save()
            akun = dataDokter.user
            akun.username = request.POST['username'].strip()
            akun.first_name = dataDokter.nama[:150]
            if request.POST.get('password'):
                akun.set_password(request.POST['password'])
            akun.save()
            messages.success(request, 'Data dokter berhasil diubah.')
            return redirect('dokter_list')
        for e in errors:
            messages.error(request, e)
    return render(request, 'master/dokter_form.html', {
        'judul': 'Edit Dokter', 'data': data, 'daftar_poli': Poli.objects.all(), 'mode_edit': True,
    })


@admin_required
def dokter_hapus(request, id):
    dataDokter = get_object_or_404(Dokter, id=id)
    if request.method == 'POST':
        try:
            # akun login ikut terhapus, profil dokter terhapus lewat CASCADE
            dataDokter.user.delete()
            messages.success(request, 'Data dokter berhasil dihapus.')
        except ProtectedError:
            messages.error(request, 'Dokter tidak bisa dihapus karena sudah memiliki data kunjungan.')
        return redirect('dokter_list')
    return render(request, 'hapus.html', {
        'judul': 'Hapus Dokter', 'objek': dataDokter, 'batal_url': 'dokter_list',
    })
