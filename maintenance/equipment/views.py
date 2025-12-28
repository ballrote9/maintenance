from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from django.views.generic import ListView, TemplateView
from .models import Equipment, MaintenanceSchedule, MaintenanceType


class HomeView(TemplateView):
    """Представление для главной страницы"""
    template_name = 'equipment/home.html'


class EquipmentListView(ListView):
    """Представление для отображения списка оборудования"""
    model = Equipment
    template_name = 'equipment/equipment_list.html'
    context_object_name = 'object_list'


class ScheduleListView(ListView):
    """Представление для отображения календарного плана технического обслуживания"""
    template_name = 'equipment/schedule.html'

    def get_context_data(self, **kwargs):
        """Строит структуру данных для календарной таблицы"""
        context = super().get_context_data(**kwargs)
        
        # Получаем горизонт планирования из GET-параметра (по умолчанию 3 месяца)
        horizon_months = int(self.request.GET.get('horizon', 3))
        # Ограничиваем допустимые значения
        if horizon_months not in [3, 6, 12]:
            horizon_months = 3
        
        # Получаем все оборудование
        equipment_list = Equipment.objects.all().order_by('name')
        
        # Получаем все запланированные работы за выбранный период
        today = date.today()
        end_date = today + relativedelta(months=horizon_months)
        
        schedules = MaintenanceSchedule.objects.filter(
            status='planned',
            scheduled_date__gte=today,
            scheduled_date__lte=end_date
        ).select_related('equipment', 'maintenance_type')
        
        # Строим словарь: {equipment_id: {date: [maintenance_type_codes]}}
        # Используем список для хранения всех типов работ на одну дату
        schedule_dict = {}
        dates_set = set()
        
        for schedule in schedules:
            eq_id = schedule.equipment.id
            s_date = schedule.scheduled_date
            maint_code = schedule.maintenance_type.code
            
            dates_set.add(s_date)
            
            if eq_id not in schedule_dict:
                schedule_dict[eq_id] = {}
            if s_date not in schedule_dict[eq_id]:
                schedule_dict[eq_id][s_date] = []
            # Добавляем код в список, если его еще нет
            if maint_code not in schedule_dict[eq_id][s_date]:
                schedule_dict[eq_id][s_date].append(maint_code)
        
        # Сортируем даты
        dates_list = sorted(dates_set)
        
        # Создаем список строк таблицы: каждая строка - список [equipment, [work_codes_lists для каждой даты]]
        table_rows = []
        for equipment in equipment_list:
            row_data = []
            for date_item in dates_list:
                work_codes = schedule_dict.get(equipment.id, {}).get(date_item, [])
                row_data.append(work_codes if work_codes else None)
            table_rows.append({
                'equipment': equipment,
                'works': row_data
            })
        
        context['table_rows'] = table_rows
        context['dates_list'] = dates_list
        context['horizon_months'] = horizon_months
        
        return context

    def get_queryset(self):
        """Возвращаем пустой queryset, так как используем get_context_data"""
        return Equipment.objects.none()


class MaintenanceTypeListView(ListView):
    """Представление для отображения справочника типов технических работ"""
    model = MaintenanceType
    template_name = 'equipment/maintenance_types_list.html'
    context_object_name = 'maintenance_types'
