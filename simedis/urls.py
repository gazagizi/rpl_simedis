from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('master/', include('master.urls')),
    path('pasien/', include('pasien.urls')),
    path('', include('pelayanan.urls')),
]
