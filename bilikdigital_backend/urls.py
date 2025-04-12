from django.contrib import admin

from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token


urlpatterns = [
    path('admin/page/', include('admin_page.urls')),
    path('admin/', admin.site.urls),
    path('api/auth/', include('authentication.urls')),
    path('api-auth/', include('rest_framework.urls')),
    path('voting/', include('voting.urls')), 
    path('api/', include('kampanye.urls')),
    path('api-token-auth/', obtain_auth_token),  # <- ini untuk login
    path('api/admin/', include('admin_page.urls')), # <- ini untuk admin
<<<<<<< HEAD
    path('api/vote/', include('voting.urls')), 
=======
>>>>>>> e867dcbf209639de182c9f7b49fa22970d9cc514
]