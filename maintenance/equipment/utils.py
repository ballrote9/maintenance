from dateutil.relativedelta import relativedelta
from .models import Equipment, MaintenanceType, MaintenanceSchedule


def generate_maintenance_schedule(equipment, horizon_months=24):
    """
    Генерирует и обновляет график технического обслуживания для оборудования.
    
    Логика работы:
    - Генерирует график только для типов работ, которые явно связаны с оборудованием
      через поле maintenance_types
    - Не удаляет существующие записи (особенно выполненные и отмененные)
    - Добавляет только новые даты для выбранных типов работ
    - Заполняет пробелы в графике для уже привязанных типов работ
    - Удаляет только запланированные записи для типов работ, которые больше не привязаны
    
    Args:
        equipment: Экземпляр модели Equipment
        horizon_months: Горизонт планирования в месяцах (по умолчанию 24)
    """
    # Получаем только связанные с оборудованием типы работ
    maintenance_types = equipment.maintenance_types.all()
    
    # Получаем дату ввода в эксплуатацию
    start_date = equipment.commissioning_date
    end_date = start_date + relativedelta(months=horizon_months)
    
    # Получаем ID всех связанных типов работ
    linked_type_ids = set(maintenance_types.values_list('id', flat=True))
    
    # Удаляем только запланированные записи для типов работ, которые больше не привязаны
    # Не трогаем выполненные и отмененные записи
    MaintenanceSchedule.objects.filter(
        equipment=equipment,
        status='planned'
    ).exclude(
        maintenance_type_id__in=linked_type_ids
    ).delete()
    
    # Если для оборудования не заданы типы работ, завершаем работу
    if not maintenance_types.exists():
        return
    
    # Получаем все существующие запланированные записи для этого оборудования
    # Группируем по типу работ и дате для быстрой проверки
    existing_schedules = MaintenanceSchedule.objects.filter(
        equipment=equipment,
        maintenance_type__in=maintenance_types
    ).values_list('maintenance_type_id', 'scheduled_date', 'status')
    
    # Создаем множество существующих комбинаций (type_id, date) для запланированных работ
    existing_planned = {
        (type_id, date) 
        for type_id, date, status in existing_schedules 
        if status == 'planned'
    }
    
    # Для каждого связанного типа работ создаем недостающие записи
    for maintenance_type in maintenance_types:
        # Начинаем с даты ввода в эксплуатацию
        current_date = start_date
        multiplier = 0
        
        # Создаем записи пока дата не превышает горизонт планирования
        while current_date <= end_date:
            # Проверяем, существует ли уже запись для этой комбинации
            if (maintenance_type.id, current_date) not in existing_planned:
                # Используем get_or_create для избежания дубликатов
                MaintenanceSchedule.objects.get_or_create(
                    equipment=equipment,
                    maintenance_type=maintenance_type,
                    scheduled_date=current_date,
                    defaults={'status': 'planned'}
                )
            
            # Прибавляем периодичность для следующей записи
            multiplier += 1
            current_date = start_date + relativedelta(months=maintenance_type.interval_months * multiplier)

