from django.urls import path
from .views import EquipmentListView, ScheduleListView, MaintenanceTypeListView

app_name = 'equipment'

urlpatterns = [
    path('equipment/', EquipmentListView.as_view(), name='equipment_list'),
    path('schedule/', ScheduleListView.as_view(), name='schedule'),
    path('maintenance-types/', MaintenanceTypeListView.as_view(), name='maintenance_types_list'),
]

