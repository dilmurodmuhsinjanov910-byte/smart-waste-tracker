from django.contrib import admin
from .models import Profile, Container, Truck, Route

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'telegram_id', 'telegram_username')
    search_fields = ('user__email', 'user__username', 'telegram_username')

@admin.register(Container)
class ContainerAdmin(admin.ModelAdmin):
    list_display = ('name', 'fill_level', 'status', 'capacity', 'updated_at')
    list_filter = ('status',)
    search_fields = ('name',)
    ordering = ('-updated_at',)

@admin.register(Truck)
class TruckAdmin(admin.ModelAdmin):
    list_display = ('truck_number', 'driver_name', 'status', 'updated_at')
    list_filter = ('status',)
    search_fields = ('truck_number', 'driver_name')

@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('name', 'truck', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'truck__truck_number')
