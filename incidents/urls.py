from django.urls import path
from .views import AdminDashboardView, IncidentCreateView, IncidentDeleteView, IncidentDetailView, IncidentListView, home
app_name = "incidents"
urlpatterns = [
    path("", home, name="home"),
    path("incidents/", IncidentListView.as_view(), name="list"),
    path("incidents/new/", IncidentCreateView.as_view(), name="create"),
    path("incidents/<int:pk>/", IncidentDetailView.as_view(), name="detail"),
    path("incidents/<int:pk>/delete/", IncidentDeleteView.as_view(), name="delete"),
    path("workspace/admin/", AdminDashboardView.as_view(), name="admin-dashboard"),
]
