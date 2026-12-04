// Pilihan dokter disesuaikan dengan poli yang dipilih
document.addEventListener('DOMContentLoaded', function () {
    var pilihPoli = document.querySelector('select#poli');
    var pilihDokter = document.querySelector('select#dokter');
    if (!pilihPoli || !pilihDokter) return;

    function saringDokter() {
        var poliId = pilihPoli.value;
        Array.prototype.forEach.call(pilihDokter.options, function (opsi) {
            if (!opsi.dataset.poli) return;
            var cocok = !poliId || opsi.dataset.poli === poliId;
            opsi.hidden = !cocok;
            if (!cocok && opsi.selected) pilihDokter.value = '';
        });
    }
    pilihPoli.addEventListener('change', saringDokter);
    saringDokter();
});
