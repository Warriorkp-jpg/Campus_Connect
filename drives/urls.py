from django.urls import path
from .views import PlacementDriveDetailView, PlacementDriveListCreateView

urlpatterns = [
    path("", PlacementDriveListCreateView.as_view(), name="drive-list-create"),
    path("<int:pk>/", PlacementDriveDetailView.as_view(), name="drive-detail"),
]
