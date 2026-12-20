from django.urls import path
from .views import PlacementDriveListCreateView

urlpatterns = [
    path("", PlacementDriveListCreateView.as_view(), name="drive-list-create"),
]
