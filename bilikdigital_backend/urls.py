from django.contrib import admin
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('kampanye.urls')),
    path('api-token-auth/', obtain_auth_token),  # <- ini untuk login
]
