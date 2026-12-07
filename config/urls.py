from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from doctors import views as doc_views
from accounts.views import logout_view

urlpatterns = [

    path('admin/', admin.site.urls),
    path('logout/', logout_view, name='logout'),

    path('', doc_views.home, name='home'),

    path('doctors/', include('doctors.urls')),
    
    path('login/', doc_views.select_login, name='select_login'),


    path('patients/', include('patients.urls')),

]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )