from django.urls import path

from .views import ApplicationListCreateView, ApplicationStatusUpdateView

urlpatterns = [
    path("", ApplicationListCreateView.as_view(), name="application-list-create"),
    path("<int:pk>/status/", ApplicationStatusUpdateView.as_view(), name="application-status"),
]
