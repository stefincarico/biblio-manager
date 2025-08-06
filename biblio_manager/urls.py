# biblio_manager/urls.py

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
        # Aggiungiamo gli URL di autenticazione predefiniti di Django
    # Questo creerà automaticamente URL come /accounts/login/, /accounts/logout/, etc.
    path('accounts/', include('django.contrib.auth.urls')),
    # Ora tutto ciò che è gestito dalla nostra app sarà all'URL radice
    path('', include('library.urls')),
]
