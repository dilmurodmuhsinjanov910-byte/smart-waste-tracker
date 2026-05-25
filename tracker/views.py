import json
import random
import time
import hmac
import hashlib
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden
from django.conf import settings
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt

from .models import Container, Truck, Route, Profile

# 1. Main Dashboard View
@login_required(login_url='login')
def dashboard(request):
    telegram_bot_username = getattr(settings, 'TELEGRAM_BOT_USERNAME', '')
    context = {
        'telegram_bot_username': telegram_bot_username,
        'user': request.user
    }
    return render(request, 'tracker/dashboard.html', context)


# 2. API View to fetch initial Map Data
@login_required(login_url='login')
def get_map_data(request):
    containers = list(Container.objects.all().values(
        'id', 'name', 'latitude', 'longitude', 'capacity', 'fill_level', 'status', 'updated_at'
    ))
    
    # Convert status to human-readable labels
    container_status_dict = dict(Container.STATUS_CHOICES)
    for c in containers:
        c['status_display'] = container_status_dict.get(c['status'], c['status'])
        if c['updated_at']:
            c['updated_at'] = c['updated_at'].strftime('%Y-%m-%d %H:%M:%S')

    trucks = list(Truck.objects.all().values(
        'id', 'truck_number', 'driver_name', 'driver_phone', 'latitude', 'longitude', 'status', 'updated_at'
    ))
    truck_status_dict = dict(Truck.STATUS_CHOICES)
    for t in trucks:
        t['status_display'] = truck_status_dict.get(t['status'], t['status'])
        if t['updated_at']:
            t['updated_at'] = t['updated_at'].strftime('%Y-%m-%d %H:%M:%S')

    routes = []
    for r in Route.objects.filter(is_active=True):
        routes.append({
            'id': r.id,
            'truck_id': r.truck.id,
            'name': r.name,
            'path_data': r.path_data,
            'is_active': r.is_active
        })

    return JsonResponse({
        'containers': containers,
        'trucks': trucks,
        'routes': routes
    })


# 3. Custom Standard Login
def login_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # django-allauth might store email as email, but User object requires username
        # Find user by email
        try:
            user_obj = User.objects.get(email=email)
            username = user_obj.username
        except User.DoesNotExist:
            username = email # Fallback

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Xush kelibsiz, {user.first_name or user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Email yoki parol noto'g'ri!")
            
    telegram_bot_username = getattr(settings, 'TELEGRAM_BOT_USERNAME', '')
    
    # Check if Google SSO is configured in database to prevent template crashes
    has_google_app = False
    try:
        from allauth.socialaccount.models import SocialApp
        has_google_app = SocialApp.objects.filter(provider='google').exists()
    except Exception:
        pass

    return render(request, 'tracker/login.html', {
        'telegram_bot_username': telegram_bot_username,
        'has_google_app': has_google_app
    })


# 4. Custom Standard Sign Up
def signup_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Bu email bilan ro'yxatdan o'tilgan!")
            return redirect('signup')
            
        # Create user
        username = email.split('@')[0] + str(random.randint(1000, 9999))
        user = User.objects.create_user(username=username, email=email, password=password)
        user.first_name = first_name
        user.save()
        
        # Log user in
        login(request, user)
        messages.success(request, "Muvaffaqiyatli ro'yxatdan o'tdingiz!")
        return redirect('dashboard')
        
    return render(request, 'tracker/signup.html')


# 5. User Logout
def logout_view(request):
    logout(request)
    messages.info(request, "Tizimdan chiqdingiz.")
    return redirect('login')


# 6. Telegram Authentication Callback
def telegram_callback(request):
    # Telegram sends data as GET parameters
    data = request.GET.dict()
    bot_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', '')
    
    if not bot_token:
        messages.error(request, "Telegram Bot Token sozlanmagan!")
        return redirect('login')

    # Verify signature
    received_hash = data.get('hash')
    if not received_hash:
        return HttpResponseForbidden("Signature missing")

    # Check expiration (e.g. 24h)
    auth_date = int(data.get('auth_date', 0))
    if time.time() - auth_date > 86400:
        return HttpResponseForbidden("Session expired")

    # Sort dictionary keys alphabetically, format "key=value", join by newline
    data_check_list = []
    for key in sorted(data.keys()):
        if key != 'hash':
            data_check_list.append(f"{key}={data[key]}")
    
    data_check_string = '\n'.join(data_check_list)
    
    # Calculate HMAC
    secret_key = hashlib.sha256(bot_token.encode('utf-8')).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode('utf-8'), hashlib.sha256).hexdigest()
    
    if not hmac.compare_digest(calculated_hash, received_hash):
        return HttpResponseForbidden("Signature verification failed")

    # Authenticate or create user
    tg_id = data.get('id')
    tg_username = data.get('username', f"tg_{tg_id}")
    first_name = data.get('first_name', '')
    last_name = data.get('last_name', '')
    photo_url = data.get('photo_url', '')

    # Try finding profile
    try:
        profile = Profile.objects.get(telegram_id=tg_id)
        user = profile.user
    except Profile.DoesNotExist:
        # Create user
        email = f"{tg_username.lower()}@telegram.com" if tg_username else f"tg_{tg_id}@telegram.com"
        username = tg_username or f"tg_{tg_id}"
        
        # Check uniqueness of username
        if User.objects.filter(username=username).exists():
            username = f"{username}_{random.randint(100, 999)}"
            
        user = User.objects.create_user(username=username, email=email)
        user.first_name = first_name
        user.last_name = last_name
        user.save()
        
        # Profile is created by signal
        profile = user.profile
        profile.telegram_id = tg_id
        profile.telegram_username = tg_username
        profile.avatar_url = photo_url
        profile.save()

    # Log user in
    login(request, user)
    messages.success(request, f"Telegram orqali xavfsiz kirdingiz! Xush kelibsiz, {user.first_name or user.username}!")
    return redirect('dashboard')


# 7. Real-time Simulator Control API
@csrf_exempt
@login_required(login_url='login')
def trigger_simulation(request):
    """
    Simulates:
    1. Trash bins filling up by a random percentage.
    2. Trucks moving slightly along their paths.
    Then triggers WebSocket broadcasts automatically.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST request required'}, status=400)

    try:
        body = json.loads(request.body)
        simulation_type = body.get('type', 'all')
    except:
        simulation_type = 'all'

    updated_containers = []
    updated_trucks = []

    # A. Simulate Container filling
    if simulation_type in ('all', 'containers'):
        containers = Container.objects.all()
        for container in containers:
            # Add random percentage to fill level, cap at 100
            fill_increment = random.uniform(5, 20)
            if container.fill_level >= 100:
                container.fill_level = 0.0 # reset if it was full for demo
            else:
                container.fill_level = min(100.0, container.fill_level + fill_increment)
            
            container.save() # Trigger WS update in save()
            updated_containers.append({
                'id': container.id,
                'name': container.name,
                'fill_level': container.fill_level,
                'status': container.status
            })

    # B. Simulate Truck movements
    if simulation_type in ('all', 'trucks'):
        routes = Route.objects.filter(is_active=True)
        for route in routes:
            truck = route.truck
            path = route.path_data # Should be list of dicts/lists: [[lat, lng], [lat, lng], ...]
            if path and len(path) > 1:
                # Find current closest index or move to next coordinate
                # For simulation, let's store/move truck coordinate towards a random point on path or just step along
                # We can store index in session or calculate next step
                # A simple method: find current coordinate on path, and move to next
                current_lat = truck.latitude
                current_lng = truck.longitude
                
                # Find current point in path (approximate matching)
                current_index = 0
                min_dist = float('inf')
                for i, pt in enumerate(path):
                    # pt can be [lat, lng] or {'lat': lat, 'lng': lng}
                    pt_lat = pt[0] if isinstance(pt, list) else pt.get('lat')
                    pt_lng = pt[1] if isinstance(pt, list) else pt.get('lng')
                    
                    dist = (current_lat - pt_lat)**2 + (current_lng - pt_lng)**2
                    if dist < min_dist:
                        min_dist = dist
                        current_index = i
                
                # Move to next index
                next_index = (current_index + 1) % len(path)
                next_point = path[next_index]
                next_lat = next_point[0] if isinstance(next_point, list) else next_point.get('lat')
                next_lng = next_point[1] if isinstance(next_point, list) else next_point.get('lng')
                
                # Update truck coordinates
                truck.latitude = next_lat
                truck.longitude = next_lng
                truck.status = 'ACTIVE'
                truck.save() # Trigger WS update in save()
                
                updated_trucks.append({
                    'id': truck.id,
                    'truck_number': truck.truck_number,
                    'latitude': truck.latitude,
                    'longitude': truck.longitude
                })

    return JsonResponse({
        'status': 'success',
        'updated_containers_count': len(updated_containers),
        'updated_trucks_count': len(updated_trucks)
    })


# 8. Add Truck API
@csrf_exempt
@login_required(login_url='login')
def add_truck(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST request required'}, status=400)
    
    try:
        data = json.loads(request.body)
        truck_number = data.get('truck_number')
        driver_name = data.get('driver_name')
        driver_phone = data.get('driver_phone', '')
        status = data.get('status', 'ACTIVE')
        
        if not truck_number or not driver_name:
            return JsonResponse({'error': 'Avtomobil raqami va haydovchi ismi kiritilishi shart!'}, status=400)
            
        # Create truck at Tashkent center
        truck = Truck.objects.create(
            truck_number=truck_number,
            driver_name=driver_name,
            driver_phone=driver_phone,
            latitude=41.311081,
            longitude=69.240562,
            status=status
        )
        
        # Get selected containers for custom route construction
        container_ids = data.get('container_ids', [])
        path_data = []
        
        if container_ids:
            from .models import Container
            selected_containers = Container.objects.filter(id__in=container_ids)
            container_map = {c.id: c for c in selected_containers}
            ordered_containers = [container_map[cid] for cid in container_ids if cid in container_map]
            
            # Start at Tashkent center, visit containers, return to Tashkent center
            path_data.append([41.311081, 69.240562])
            for c in ordered_containers:
                path_data.append([float(c.latitude), float(c.longitude)])
            path_data.append([41.311081, 69.240562])
        else:
            # Build default loop route around Tashkent center
            path_data = [
                [41.311081, 69.240562],
                [41.3150, 69.2420],
                [41.3180, 69.2480],
                [41.3130, 69.2550],
                [41.311081, 69.240562]
            ]
        
        # Attempt to get real road coordinates for this path
        import requests
        try:
            coords = ';'.join([f'{pt[1]},{pt[0]}' for pt in path_data])
            url = f'https://router.project-osrm.org/route/v1/driving/{coords}?geometries=geojson&overview=full'
            r = requests.get(url, timeout=4)
            res_data = r.json()
            if res_data.get('routes'):
                path_data = [[pt[1], pt[0]] for pt in res_data['routes'][0]['geometry']['coordinates']]
        except Exception as e:
            print('OSRM error during dynamic route creation:', e)
 
        route = Route.objects.create(
            truck=truck,
            name=f'{truck.truck_number} yo\'nalishi',
            path_data=path_data,
            is_active=True
        )
 
        return JsonResponse({
            'status': 'success',
            'truck': {
                'id': truck.id,
                'truck_number': truck.truck_number,
                'driver_name': truck.driver_name,
                'driver_phone': truck.driver_phone,
                'latitude': truck.latitude,
                'longitude': truck.longitude,
                'status': truck.status,
                'status_display': truck.get_status_display()
            },
            'route': {
                'id': route.id,
                'name': route.name,
                'path_data': route.path_data
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
