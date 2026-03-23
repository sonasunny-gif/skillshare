from django.shortcuts import render, redirect, get_object_or_404
from . models import *
from django.contrib import messages
from django.contrib.auth.models import User, auth
from . decorators import *
from .decorators import role_required
from datetime import date
import requests, math
import datetime
from django.db.models import Q
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Avg


def home(request):
    return render(request,'home.html',{
        "skills": Skill.objects.filter(is_available=True),
        "categories": SkillCategory.objects.all()
    })


def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        zip_code = request.POST.get("zip_code")
        user_role = request.POST.get("user_role")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("register")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        Registration.objects.create(
            user=user,
            phone=phone,
            zip_code=zip_code,
            user_role=user_role,
            password=password
        )

        messages.success(request, "Registration successful. Please login.")
        return redirect("home")

    return render(request, "register.html")


@role_required('admin')
def update_prof_adm(request):
    reg = Registration.objects.filter(user = request.user).first()
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        phone = request.POST.get("phone")
        zip_code = request.POST.get("zip_code")

        if User.objects.exclude(id=request.user.id).filter(username = username).exists():
            messages.error(request, "Username already taken")
            return redirect("update_prof_adm")

        # Update Django User model
        user = request.user
        if password:
            user.set_password(password)
        user.username = username
        user.email = email
        user.save()

        # Update Registration model
        if reg:
            reg.phone = phone
            if password:
                reg.password = password
            reg.zip_code = zip_code
            reg.save()

        messages.success(request, "Profile updated successfully")
        return redirect("admin_home")

    context = {
        "reg": reg
    }

    return render(request, "update_prof_adm.html", context)


@role_required('user')
def update_prof_user(request):
    reg = Registration.objects.filter(user = request.user).first()

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        zip_code = request.POST.get("zip_code")

        # Prevent duplicate username
        if User.objects.exclude(id=request.user.id).filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect("update_prof_user")

        # Update User model
        user = request.user
        if password:
            user.set_password(password)
        user.username = username
        user.email = email
        user.save()

        # Update Registration model
        if reg:
            reg.phone = phone
            if password:
                reg.password = password
            reg.zip_code = zip_code
            reg.save()

        messages.success(request, "Profile updated successfully")
        return redirect("user_home")

    context = {
        "reg": reg
    }

    return render(request, "update_prof_user.html", context)


@role_required('worker')
def update_prof_worker(request):
    user = request.user
    kmk = Registration.objects.get(id = request.session['logg'])
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        user.username = username
        user.email = email
        if password:
            user.set_password(password)
            user.save()
            kmk.password = password
            kmk.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('worker_home')
    return render(request, 'update_prof_worker.html', {'user': user})


@role_required('worker')
def upd_loc_worker(request):
    if request.method == 'POST':
        latitude = request.POST.get("latitude")
        longitude = request.POST.get("longitude")

        address = ""

        if latitude and longitude:
            url = "https://nominatim.openstreetmap.org/reverse"
            params = {
                "lat": latitude,
                "lon": longitude,
                "format": "json"
            }

            headers = {
                "User-Agent": "hyper-management-system"
            }

            response = requests.get(url, params=params, headers=headers)

            if response.status_code == 200:
                data = response.json()
                address = data.get("display_name", "")

        kmk = Registration.objects.get(user = request.user)
        kmk.current_location = address
        kmk.latitude = latitude
        kmk.longitude = longitude
        kmk.save()
        messages.success(request, "Location updated successfully")
    return redirect('worker_home')


@role_required('user')
def upd_loc_user(request):
    if request.method == 'POST':
        latitude = request.POST.get("latitude")
        longitude = request.POST.get("longitude")

        address = ""

        if latitude and longitude:
            url = "https://nominatim.openstreetmap.org/reverse"
            params = {
                "lat": latitude,
                "lon": longitude,
                "format": "json"
            }

            headers = {
                "User-Agent": "hyper-management-system"
            }

            response = requests.get(url, params=params, headers=headers)

            if response.status_code == 200:
                data = response.json()
                address = data.get("display_name", "")

        kmk = Registration.objects.get(user = request.user)
        kmk.current_location = address
        kmk.latitude = latitude
        kmk.longitude = longitude
        kmk.save()
        messages.success(request, "Location updated successfully")
    return redirect('user_home')


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = auth.authenticate(request, username=username, password=password)

        if user is None:
            messages.error(request, "Invalid username or password")
            return redirect("login")

        auth.login(request, user)

        reg = Registration.objects.filter(user=user).first()
        if not reg:
            messages.error(request, "Account role not found")
            return redirect("login")

        request.session['logg'] = reg.id

        if reg.user_role == 'admin':
            return redirect("admin_home")
        elif reg.user_role == 'user':
            return redirect("user_home")
        elif reg.user_role == 'worker':
            return redirect("worker_home")

        messages.error(request, "Invalid role")
        return redirect("login")

    return render(request, "login.html")


@role_required('admin')
def admin_home(request):
    return render(request,'admin_home.html')


@role_required('user')
def user_home(request):
    gtg = Registration.objects.get(user = request.user)
    return render(request, 'user_home.html', {'gtg': gtg})


@role_required('worker')
def worker_home(request):
    gtg = Registration.objects.get(user = request.user)
    return render(request,'worker_home.html',{'gtg':gtg})


@role_required('admin')
def user_list_adm(request):
    users = Registration.objects.filter(user_role = 'user')
    return render(request, 'user_list_adm.html', {'users': users})


@role_required('admin')
def toggle_user_status_adm(request, user_id):
    user = User.objects.get(id = user_id)
    if user == request.user:
        return redirect('user_list_adm')
    user.is_active = not user.is_active
    user.save()
    return redirect('user_list_adm')


@role_required('admin')
def workers_list_adm(request):
    users = Registration.objects.filter(user_role='worker')
    return render(request, 'workers_list_adm.html', {'users': users})


@role_required('admin')
def toggle_worker_status_adm(request, user_id):
    user = User.objects.get(id = user_id)
    if user == request.user:
        return redirect('workers_list_adm')
    user.is_active = not user.is_active
    user.save()
    return redirect('workers_list_adm')


@role_required('admin')
def skill_list_adm(request):
    skills = SkillCategory.objects.all().order_by('-id')
    return render(request, 'skill_list_adm.html', {'skills': skills})


@role_required('admin')
def add_skill_adm(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        SkillCategory.objects.create(
            name=name,
            description=description
        )
        return redirect('skill_list_adm')
    return render(request, 'add_skill_adm.html')


@role_required('admin')
def edit_skill_adm(request, id):
    skill = SkillCategory.objects.get(id=id)
    if request.method == 'POST':
        skill.name = request.POST.get('name')
        skill.description = request.POST.get('description')
        skill.save()
        return redirect('skill_list_adm')
    return render(request, 'edit_skill_adm.html', {'skill': skill})


@role_required('admin')
def delete_skill_adm(request, id):
    skill = SkillCategory.objects.get(id=id)
    skill.delete()
    return redirect('skill_list_adm')


@role_required('worker')
def skill_list_worker(request):
    worker = Registration.objects.get(user = request.user)
    skills = Skill.objects.filter(worker = worker).order_by('-id')
    return render(request, 'skill_list_worker.html', {'skills': skills})


@role_required('worker')
def add_skill_worker(request):
    worker = Registration.objects.get(user=request.user)
    if request.method == 'POST':
        Skill.objects.create(
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            price=request.POST.get('price'),
            category_id=request.POST.get('category'),
            worker=worker,
            is_available=True if request.POST.get('is_available') else False
        )
        return redirect('skill_list_worker')
    categories = SkillCategory.objects.all()
    return render(request, 'add_skill_worker.html', {'categories': categories})


@role_required('worker')
def edit_skill_worker(request, id):
    worker = Registration.objects.get(user = request.user)
    skill = get_object_or_404(Skill, id = id, worker = worker)
    if request.method == 'POST':
        skill.title = request.POST.get('title')
        skill.description = request.POST.get('description')
        skill.price = request.POST.get('price')
        skill.category_id = request.POST.get('category')
        skill.is_available = True if request.POST.get('is_available') else False
        skill.save()
        return redirect('skill_list_worker')
    categories = SkillCategory.objects.all()
    return render(request, 'edit_skill_worker.html', {'skill': skill,'categories': categories})


@role_required('worker')
def delete_skill_worker(request, id):
    worker = Registration.objects.get(user = request.user)
    skill = get_object_or_404(Skill, id = id, worker = worker)
    skill.delete()
    return redirect('skill_list_worker')


@role_required('user')
def explore_services_user(request):
    user_reg = Registration.objects.get(id=request.session['logg'])

    skills = Skill.objects.filter(is_available=True)

    # Search filter
    query = request.GET.get('q')
    if query:
        skills = skills.filter(title__icontains = query, is_available = True)

    def calculate_distance(lat1, lon1, lat2, lon2):
        R = 6371  # KM

        lat1 = math.radians(float(lat1))
        lon1 = math.radians(float(lon1))
        lat2 = math.radians(float(lat2))
        lon2 = math.radians(float(lon2))

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return round(R * c, 2)

    skills_with_distance = []

    for skill in skills:
        worker = skill.worker

        # Avoid crash if coordinates missing
        if user_reg.latitude and worker.latitude:
            distance = calculate_distance(
                user_reg.latitude,
                user_reg.longitude,
                worker.latitude,
                worker.longitude
            )
        else:
            distance = 9999  # far away fallback

        skill.distance = distance
        skills_with_distance.append(skill)

    # Sort by nearest
    skills_with_distance.sort(key=lambda x: x.distance)
    print(skills_with_distance)

    return render(request,'explore_services_user.html',{'skills': skills_with_distance,'query': query})


@role_required('user')
def book_service_user(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id)
    user = Registration.objects.get(user=request.user)

    if request.method == "POST":
        start_time = request.POST.get("start_time")
        end_time = request.POST.get("end_time")
        start_time = datetime.datetime.fromisoformat(start_time)
        end_time = datetime.datetime.fromisoformat(end_time)

        if start_time < datetime.datetime.now():
            messages.error(request, "Cannot book for past time.")
            return redirect(request.path)

        if end_time < datetime.datetime.now():
            messages.error(request, "Cannot book for past time.")
            return redirect(request.path)


        # 🚫 Prevent invalid time range
        if start_time >= end_time:
            messages.error(request, "End time must be after start time.")
            return redirect(request.path)

        # 🔎 Check if worker already booked in this time range
        conflicting_booking = Booking.objects.filter(
            skill__worker=skill.worker
        ).filter(
            Q(start_time__lt=end_time) & Q(end_time__gt=start_time)
        ).exists()

        if conflicting_booking:
            messages.error(request, "Worker is already booked in this time range.")
            return redirect(request.path)

        # ✅ Create booking
        tfg = Booking()
        tfg.start_time = start_time
        tfg.end_time = end_time
        tfg.status = "Pending"
        tfg.user = user
        tfg.skill = skill
        tfg.save()

        hgh = Notification()
        hgh.message = hgh.message = f"Booking for {skill.title} with {skill.worker.user.username} \
        from {tfg.start_time.strftime('%d %b %Y %H:%M')} to {tfg.end_time.strftime('%d %b %Y %H:%M')} has been created."
        hgh.user = user
        hgh.save()

        messages.success(request, "Booking request sent successfully!")
        return redirect('my_bookings_user')

    return render(request, 'book_service_user.html', {'skill': skill})

@role_required('user')
def my_bookings_user(request):
    user = Registration.objects.get(user = request.user)
    bookings = Booking.objects.filter(user = user).order_by('-created_at')
    return render(request, 'my_bookings_user.html', {'bookings': bookings})


def booking_chat(request, booking_id):
    booking = get_object_or_404(Booking, id = booking_id)
    user_reg = Registration.objects.get(user = request.user)
    if user_reg != booking.user and user_reg != booking.skill.worker:
        messages.error(request, "Unauthorized access.")
        return redirect('user_home')
    chat_messages = Message.objects.filter(booking = booking).order_by('timestamp')
    chat_messages.filter(receiver=user_reg, is_read=False).update(is_read=True)
    return render(request, 'booking_chat.html', {
        'booking': booking,
        'messages_s': chat_messages,
        'current_user': user_reg
    })


def send_message(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    sender = Registration.objects.get(user=request.user)

    # 🔐 Security check
    if sender != booking.user and sender != booking.skill.worker:
        return JsonResponse({"status": "unauthorized"}, status=403)

    if request.method == "POST":
        text = request.POST.get("message")

        if not text:
            return JsonResponse({"status": "error"})

        if sender == booking.user:
            receiver = booking.skill.worker
        else:
            receiver = booking.user

        msg = Message.objects.create(
            message=text,
            sender=sender,
            receiver=receiver,
            booking=booking
        )

        return JsonResponse({
            "status": "success",
            "message": msg.message,
            "timestamp": msg.timestamp.strftime("%d %b %H:%M"),
        })

    return JsonResponse({"status": "invalid"})


def get_messages(request, booking_id):
    last_id = request.GET.get("last_id", 0)

    messages = Message.objects.filter(
        booking_id=booking_id,
        id__gt=last_id
    ).order_by("timestamp")

    data = []
    for msg in messages:
        data.append({
            "id": msg.id,
            "message": msg.message,
            "sender_id": msg.sender.id,
            "timestamp": msg.timestamp.strftime("%d %b %H:%M")
        })

    return JsonResponse({"messages": data})


def delete_message(request, message_id):
    message = get_object_or_404(Message, id=message_id)
    if request.user.registration == message.sender:
        message.delete()
    return JsonResponse({"status": "success"})


def add_review_user(request, booking_id):
    booking = get_object_or_404(Booking, id = booking_id)

    # Prevent duplicate review
    if hasattr(booking, "review"):
        messages.error(request, "Review already submitted.")
        return redirect("my_bookings_user")

    if request.method == "POST":
        rating = request.POST.get("rating")
        comment = request.POST.get("comment")

        Review.objects.create(
            rating=rating,
            comment=comment,
            reviewer=request.user.registration,
            worker=booking.skill.worker,
            booking=booking
        )

        messages.success(request, "Review submitted successfully.")
        return redirect("my_bookings_user")

    return render(request, "add_review_user.html", {"booking": booking})


@role_required('worker')
def tasks_worker(request):
    worker = Registration.objects.get(user=request.user)
    bookings = Booking.objects.filter(skill__worker=worker).order_by('-created_at')
    return render(request, 'tasks_worker.html', {'bookings': bookings})


@role_required('worker')
def upd_book_stat_worker(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    worker = Registration.objects.get(user=request.user)
    if booking.skill.worker != worker:
        return redirect('tasks_worker')
    status = request.GET.get('status')
    if status in ['Approved', 'Rejected', 'Completed']:
        booking.status = status
        booking.save()
    return redirect('tasks_worker')


@role_required('worker')
def reviews_worker(request):
    kmk = Registration.objects.get(id=request.session['logg'])
    reviews = kmk.reviews_received.all()
    avg_rating = reviews.aggregate(Avg("rating"))["rating__avg"]
    return render(request,'reviews_worker.html',{"avg_rating": avg_rating,'reviews':reviews})


@role_required('admin')
def reviews_adm(request):
    reviews = Review.objects.select_related(
        "worker__user",
        "reviewer__user",
        "booking"
    ).order_by("-created_at")

    return render(request, "reviews_adm.html", {"reviews": reviews})


@role_required('admin')
def delete_review_adm(request, review_id):
    review = get_object_or_404(Review, id=review_id)
    review.delete()
    return JsonResponse({"status": "success"})


@role_required('admin')
def book_notify_adm(request):
    jnj = Notification.objects.all()
    return render(request,'book_notify_adm.html',{'jnj':jnj})


@role_required('admin')
def delete_notification_adm(request, id):
    notify = Notification.objects.get(id = id)
    notify.delete()
    return redirect('book_notify_adm')


def logout_view(request):
    auth.logout(request)
    return redirect('login')
