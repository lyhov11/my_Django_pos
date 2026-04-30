from django.contrib import admin
from django.urls import path, include
from django.views.generic.base import RedirectView
# THESE TWO IMPORTS WERE MISSING:
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', RedirectView.as_view(url='/accounts/login/')),
    path('admin/', admin.site.urls),
    path('sales/', include('sales.urls')),   
    path('wheeltimer/', include('wheeltimer.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
]

# This part now has the imports it needs to work
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)