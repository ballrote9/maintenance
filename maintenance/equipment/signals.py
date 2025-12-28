from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from .models import Equipment
from .utils import generate_maintenance_schedule


@receiver(post_save, sender=Equipment)
def generate_schedule_on_equipment_save(sender, instance, created, **kwargs):
    """
    Сигнал для автоматической генерации графика обслуживания
    при сохранении объекта Equipment (первое создание или обновление основных полей).
    
    Избегает рекурсии через проверку флага _generating_schedule.
    """
    # Проверяем, не происходит ли уже генерация графика для этого объекта
    if hasattr(instance, '_generating_schedule'):
        return
    
    # Устанавливаем флаг, чтобы избежать рекурсии
    instance._generating_schedule = True
    
    try:
        # Генерируем график обслуживания только если оборудование уже сохранено в БД
        # и у него есть связанные типы работ
        if instance.pk and instance.maintenance_types.exists():
            generate_maintenance_schedule(instance)
    finally:
        # Удаляем флаг после завершения
        delattr(instance, '_generating_schedule')


@receiver(m2m_changed, sender=Equipment.maintenance_types.through)
def generate_schedule_on_maintenance_types_change(sender, instance, action, **kwargs):
    """
    Сигнал для автоматической генерации графика обслуживания
    при изменении связей ManyToMany между Equipment и MaintenanceType.
    
    Обрабатывает случаи:
    - post_add: добавление новых типов работ
    - post_remove: удаление типов работ (удаляет только запланированные записи)
    - post_clear: очистка всех типов работ
    """
    # Проверяем, не происходит ли уже генерация графика для этого объекта
    if hasattr(instance, '_generating_schedule'):
        return
    
    # Обрабатываем только действия после изменения связей
    if action in ('post_add', 'post_remove', 'post_clear'):
        # Устанавливаем флаг, чтобы избежать рекурсии
        instance._generating_schedule = True
        
        try:
            # Генерируем/обновляем график обслуживания
            generate_maintenance_schedule(instance)
        finally:
            # Удаляем флаг после завершения
            delattr(instance, '_generating_schedule')

