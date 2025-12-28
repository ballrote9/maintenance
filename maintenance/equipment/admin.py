from django.contrib import admin
from .models import Equipment, MaintenanceType, MaintenanceSchedule


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    """Админ-класс для модели Equipment"""
    list_display = ('name', 'inventory_number', 'commissioning_date')
    search_fields = ('name', 'inventory_number')
    list_filter = ('commissioning_date', 'maintenance_types')
    filter_horizontal = ('maintenance_types',)
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'inventory_number', 'commissioning_date')
        }),
        ('Типы работ', {
            'fields': ('maintenance_types',),
            'description': 'Выберите типы работ, которые должны выполняться для этого оборудования. График обслуживания будет сгенерирован только для выбранных типов работ.'
        }),
    )


@admin.register(MaintenanceType)
class MaintenanceTypeAdmin(admin.ModelAdmin):
    """Админ-класс для модели MaintenanceType"""
    list_display = ('code', 'interval_months')
    list_editable = ('interval_months',)
    list_filter = ('code',)


@admin.register(MaintenanceSchedule)
class MaintenanceScheduleAdmin(admin.ModelAdmin):
    """Админ-класс для модели MaintenanceSchedule"""
    list_display = ('equipment', 'maintenance_type', 'scheduled_date', 'status')
    list_filter = ('equipment', 'maintenance_type', 'status', 'scheduled_date')
    search_fields = ('equipment__name', 'equipment__inventory_number')
    date_hierarchy = 'scheduled_date'
