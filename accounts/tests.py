from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class LoginTest(TestCase):
    def setUp(self):
        User.objects.create_user('admin', '', 'admin123', is_staff=True)

    def test_login_benar(self):
        respon = self.client.post(reverse('login'), {'username': 'admin', 'password': 'admin123'})
        self.assertRedirects(respon, reverse('dashboard'))

    def test_login_salah(self):
        respon = self.client.post(reverse('login'), {'username': 'admin', 'password': 'salah'})
        self.assertContains(respon, 'Username atau password salah')

    def test_halaman_tanpa_login_diarahkan_ke_login(self):
        for url in ['dashboard', 'pasien_list', 'kunjungan_list', 'dokter_list', 'poli_list']:
            respon = self.client.get(reverse(url))
            self.assertRedirects(respon, '/accounts/login/?next=' + reverse(url))

    def test_logout(self):
        self.client.login(username='admin', password='admin123')
        self.client.post(reverse('logout'))
        respon = self.client.get(reverse('dashboard'))
        self.assertEqual(respon.status_code, 302)
