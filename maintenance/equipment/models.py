from django.db import models


class Equipment(models.Model):
    """Модель оборудования"""
    name = models.CharField(
        max_length=255,
        verbose_name='Название'
    )
    inventory_number = models.CharField(
        max_length=255,
        unique=True,
        verbose_name='Инвентарный номер'
    )
    commissioning_date = models.DateField(
        verbose_name='Дата ввода в эксплуатацию'
    )
    maintenance_types = models.ManyToManyField(
        'MaintenanceType',
        related_name='equipment',
        verbose_name='Типы работ',
        help_text='Выберите типы работ, которые должны выполняться для этого оборудования'
    )

    class Meta:
        verbose_name = 'Оборудование'
        verbose_name_plural = 'Оборудование'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.inventory_number})"


class MaintenanceType(models.Model):
    """Модель типов работ по техническому обслуживанию"""
    MAINTENANCE_TYPE_CHOICES = [
        ('TO', 'Техосмотр'),
        ('TR', 'Техремонт'),
        ('KR', 'Капремонт'),
    ]

    code = models.CharField(
        max_length=2,
        choices=MAINTENANCE_TYPE_CHOICES,
        verbose_name='Тип работ'
    )
    interval_months = models.PositiveSmallIntegerField(
        verbose_name='Периодичность (мес)'
    )

    class Meta:
        verbose_name = 'Тип работ'
        verbose_name_plural = 'Типы работ'
        ordering = ['code']

    def __str__(self):
        return f"{self.get_code_display()} - {self.interval_months} мес."


class MaintenanceSchedule(models.Model):
    """Модель графика работ по техническому обслуживанию"""
    STATUS_CHOICES = [
        ('planned', 'Запланировано'),
        ('completed', 'Выполнено'),
        ('cancelled', 'Отменено'),
    ]

    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.CASCADE,
        related_name='maintenance_schedules',
        verbose_name='Оборудование'
    )
    maintenance_type = models.ForeignKey(
        MaintenanceType,
        on_delete=models.CASCADE,
        related_name='schedules',
        verbose_name='Тип работ'
    )
    scheduled_date = models.DateField(
        verbose_name='Запланированная дата'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='planned',
        verbose_name='Статус'
    )

    class Meta:
        verbose_name = 'График работ'
        verbose_name_plural = 'Графики работ'
        ordering = ['scheduled_date', 'equipment']
        unique_together = [['equipment', 'maintenance_type', 'scheduled_date']]

    def __str__(self):
        return f"{self.equipment.name} - {self.maintenance_type.get_code_display()} ({self.scheduled_date})"
