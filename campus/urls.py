"""
URL configuration for campus project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path,include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from accounts.token_serializers import CampusConnectTokenSerializer
from campus.dashboard_views import TpoDashboardView, RecruiterDashboardView


class CampusConnectTokenView(TokenObtainPairView):
    serializer_class = CampusConnectTokenSerializer



urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/accounts/login/',CampusConnectTokenView.as_view() , name='token_obtain_pair'),
    path('api/accounts/token/refresh/',TokenRefreshView.as_view() ,name='token_refresh'),
    
    # accounts
    path('api/accounts/',include('accounts.urls')),
    path('api/drives/',include('drives.urls')),
    path('api/applications/',include('application.urls')),
    path('api/dashboard/tpo/', TpoDashboardView.as_view(), name='tpo-dashboard'),
    path('api/dashboard/recruiter/', RecruiterDashboardView.as_view(), name='recruiter-dashboard'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
