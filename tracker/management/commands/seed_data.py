import random
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tracker.models import Container, Truck, Route

class Command(BaseCommand):
    help = 'Seeds the database with initial demo data for Tashkent'

    def handle(self, *args, **options):
        self.stdout.write('Database tozalash boshlandi...')
        
        # Clear existing data
        Route.objects.all().delete()
        Truck.objects.all().delete()
        Container.objects.all().delete()
        
        self.stdout.write('Asosiy ma\'lumotlar yaratilmoqda...')

        # 1. Create Default Admin User if not exists
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser('admin', 'admin@mail.com', 'admin123')
            admin_user.first_name = "Dilmurod"
            admin_user.last_name = "Muxsinjonov"
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Admin foydalanuvchisi yaratildi: username=admin, password=admin123'))
        else:
            self.stdout.write('Admin foydalanuvchisi allaqachon mavjud.')

        # 2. Create Containers in Tashkent area
        containers_data = [
            {
                "name": "Amir Temur Xiyoboni (Markaz)",
                "latitude": 41.3121,
                "longitude": 69.2787,
                "capacity": 1200.0,
                "fill_level": random.randint(15, 85)
            },
            {
                "name": "Mustaqillik Maydoni (Metro oldi)",
                "latitude": 41.3168,
                "longitude": 69.2612,
                "capacity": 1000.0,
                "fill_level": random.randint(20, 98)
            },
            {
                "name": "Tashkent City (Park kirish)",
                "latitude": 41.3115,
                "longitude": 69.2458,
                "capacity": 1500.0,
                "fill_level": random.randint(5, 50)
            },
            {
                "name": "Oloy Bozori (Avtoturargoh)",
                "latitude": 41.3215,
                "longitude": 69.2798,
                "capacity": 1200.0,
                "fill_level": random.randint(40, 95)
            },
            {
                "name": "Chilonzor Metro (1-bekat)",
                "latitude": 41.2825,
                "longitude": 69.2085,
                "capacity": 1000.0,
                "fill_level": random.randint(10, 80)
            },
            {
                "name": "Oybek Metro (Glinka ko'chasi)",
                "latitude": 41.3006,
                "longitude": 69.2675,
                "capacity": 1200.0,
                "fill_level": random.randint(50, 92)
            }
        ]

        created_containers = []
        for c in containers_data:
            container = Container.objects.create(
                name=c["name"],
                latitude=c["latitude"],
                longitude=c["longitude"],
                capacity=c["capacity"],
                fill_level=c["fill_level"]
            )
            created_containers.append(container)
            self.stdout.write(f'Konteyner qo\'shildi: {container.name}')

        # 3. Create Waste Collection Trucks
        trucks_data = [
            {
                "truck_number": "01 A 777 AA",
                "driver_name": "Sherzod Alimov",
                "driver_phone": "+998901234567",
                "latitude": 41.311081,
                "longitude": 69.240562,
                "status": "ACTIVE"
            },
            {
                "truck_number": "01 Z 999 ZZ",
                "driver_name": "Bobur Karimov",
                "driver_phone": "+998909876543",
                "latitude": 41.3115,
                "longitude": 69.2458,
                "status": "INACTIVE"
            }
        ]

        created_trucks = []
        for t in trucks_data:
            truck = Truck.objects.create(
                truck_number=t["truck_number"],
                driver_name=t["driver_name"],
                driver_phone=t["driver_phone"],
                latitude=t["latitude"],
                longitude=t["longitude"],
                status=t["status"]
            )
            created_trucks.append(truck)
            self.stdout.write(f'Yuk mashinasi qo\'shildi: {truck.truck_number}')

        # 4. Create Collection Routes
        import requests
        def get_real_route(points):
            coords = ";".join([f"{pt[1]},{pt[0]}" for pt in points])
            url = f"https://router.project-osrm.org/route/v1/driving/{coords}?geometries=geojson&overview=full"
            try:
                r = requests.get(url, timeout=5)
                data = r.json()
                if data.get('routes'):
                    return [[pt[1], pt[0]] for pt in data['routes'][0]['geometry']['coordinates']]
            except Exception as e:
                print("OSRM API error:", e)
            return points

        # Route 1: Loop through center, mustaqillik, oloy, amir temur, oybek
        path_1 = [
            [41.311081, 69.240562], # Start
            [41.3168, 69.2612],    # Mustaqillik
            [41.3215, 69.2798],    # Oloy
            [41.3121, 69.2787],    # Amir Temur
            [41.3006, 69.2675],    # Oybek
            [41.311081, 69.240562] # End
        ]
        real_path_1 = get_real_route(path_1)
        
        route_1 = Route.objects.create(
            truck=created_trucks[0],
            name="Markaziy yo'nalish #1 (Aylanma)",
            path_data=real_path_1,
            is_active=True
        )
        self.stdout.write(f'Marshrut yaratildi: {route_1.name}')

        # Route 2: Loop through Tashkent City, Chilonzor
        path_2 = [
            [41.3115, 69.2458], # Start (Tashkent City)
            [41.2950, 69.2250],
            [41.2825, 69.2085], # Chilonzor Metro
            [41.2900, 69.2300],
            [41.3115, 69.2458]  # End
        ]
        real_path_2 = get_real_route(path_2)
        
        route_2 = Route.objects.create(
            truck=created_trucks[1],
            name="Chilonzor-City yo'nalish #2",
            path_data=real_path_2,
            is_active=True
        )
        self.stdout.write(f'Marshrut yaratildi: {route_2.name}')

        self.stdout.write(self.style.SUCCESS('Barcha test ma\'lumotlari muvaffaqiyatli yuklandi!'))

