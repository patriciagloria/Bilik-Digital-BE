from django.contrib import admin
from django.urls import include, include, path, include, include
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('authentication.urls')),
    path('api-auth/', include('rest_framework.urls')),
    path('', include('admin_page.urls')),
    path('dj-rest-auth/', include('dj_rest_auth.urls')),
    path('voting/', include('voting.urls')), 
    path('api/', include('kampanye.urls')),
    path('api-token-auth/', obtain_auth_token),  # <- ini untuk login
]
