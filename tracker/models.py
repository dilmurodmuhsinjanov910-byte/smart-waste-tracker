from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# Profile for extra user data (like Telegram integration)
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    telegram_id = models.CharField(max_length=50, blank=True, null=True, unique=True)
    telegram_username = models.CharField(max_length=100, blank=True, null=True)
    avatar_url = models.URLField(max_length=500, blank=True, null=True)

    def __str__(self):
        return f"{self.user.email or self.user.username} Profile"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if not hasattr(instance, 'profile'):
        Profile.objects.create(user=instance)
    instance.profile.save()


# Waste Container model
class Container(models.Model):
    STATUS_CHOICES = [
        ('EMPTY', 'Bo\'sh (<30%)'),
        ('HALF', 'Qisman to\'la (30%-80%)'),
        ('FULL', 'To\'la (80%-95%)'),
        ('OVERFLOW', 'To\'lib toshgan (>95%)'),
    ]

    name = models.CharField(max_length=100, verbose_name="Konteyner nomi/Manzili")
    latitude = models.FloatField(verbose_name="Kenglik (Latitude)")
    longitude = models.FloatField(verbose_name="Uzunlik (Longitude)")
    capacity = models.FloatField(default=1000.0, verbose_name="Sig'imi (Litr)")
    fill_level = models.FloatField(default=0.0, verbose_name="To'lish foizi (%)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='EMPTY', verbose_name="Holati")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan vaqti")

    def save(self, *args, **kwargs):
        # Auto-update status based on fill level
        if self.fill_level < 30:
            self.status = 'EMPTY'
        elif self.fill_level < 80:
            self.status = 'HALF'
        elif self.fill_level < 95:
            self.status = 'FULL'
        else:
            self.status = 'OVERFLOW'
        super().save(*args, **kwargs)

        # Trigger websocket update after saving
        try:
            from channels.layers import get_channel_layer
            from asgiref.sync import async_to_sync
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    'map_updates',
                    {
                        'type': 'map_message',
                        'message': {
                            'type': 'container_update',
                            'id': self.id,
                            'name': self.name,
                            'latitude': self.latitude,
                            'longitude': self.longitude,
                            'fill_level': self.fill_level,
                            'status': self.status,
                            'status_display': self.get_status_display(),
                            'capacity': self.capacity,
                            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S')
                        }
                    }
                )
        except Exception as e:
            print(f"Failed to send WS update: {e}")

    def __str__(self):
        return f"{self.name} ({self.fill_level}%)"


# Waste Collection Truck model
class Truck(models.Model):
    STATUS_CHOICES = [
        ('ACTIVE', 'Navbatchilikda (Faol)'),
        ('INACTIVE', 'Kutish rejimida'),
        ('MAINTENANCE', 'Ta\'mirlashda'),
    ]

    truck_number = models.CharField(max_length=50, unique=True, verbose_name="Mashina raqami (Raqam belgisi)")
    driver_name = models.CharField(max_length=100, verbose_name="Haydovchi ismi")
    driver_phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Telefon raqami")
    latitude = models.FloatField(verbose_name="Kenglik (Latitude)")
    longitude = models.FloatField(verbose_name="Uzunlik (Longitude)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='INACTIVE', verbose_name="Holati")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan vaqti")

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Trigger websocket update after saving
        try:
            from channels.layers import get_channel_layer
            from asgiref.sync import async_to_sync
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    'map_updates',
                    {
                        'type': 'map_message',
                        'message': {
                            'type': 'truck_update',
                            'id': self.id,
                            'truck_number': self.truck_number,
                            'driver_name': self.driver_name,
                            'driver_phone': self.driver_phone or '',
                            'latitude': self.latitude,
                            'longitude': self.longitude,
                            'status': self.status,
                            'status_display': self.get_status_display(),
                            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S')
                        }
                    }
                )
        except Exception as e:
            print(f"Failed to send WS update: {e}")

    def __str__(self):
        return f"{self.truck_number} - {self.driver_name}"


# Delivery / Collection Route model
class Route(models.Model):
    truck = models.ForeignKey(Truck, on_delete=models.CASCADE, related_name='routes', verbose_name="Mashina")
    name = models.CharField(max_length=150, verbose_name="Yo'nalish nomi")
    path_data = models.JSONField(default=list, verbose_name="Yo'nalish koordinatalari (JSON)")
    is_active = models.BooleanField(default=True, verbose_name="Faol yo'nalish")
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Trigger websocket update after saving
        try:
            from channels.layers import get_channel_layer
            from asgiref.sync import async_to_sync
            channel_layer = get_channel_layer()
            if channel_layer:
                async_to_sync(channel_layer.group_send)(
                    'map_updates',
                    {
                        'type': 'map_message',
                        'message': {
                            'type': 'route_update',
                            'id': self.id,
                            'truck_id': self.truck.id,
                            'name': self.name,
                            'path_data': self.path_data,
                            'is_active': self.is_active
                        }
                    }
                )
        except Exception as e:
            print(f"Failed to send WS update: {e}")

    def __str__(self):
        return f"{self.name} ({self.truck.truck_number})"
