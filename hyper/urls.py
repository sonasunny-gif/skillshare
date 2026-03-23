from django.urls import path
import hyper.views

urlpatterns = [
    path('',hyper.views.home,name = 'home'),
    path('home', hyper.views.home, name='home'),

    path("register/", hyper.views.register, name="register"),

    path("update_prof_adm", hyper.views.update_prof_adm, name="update_prof_adm"),
    path('update_prof_user', hyper.views.update_prof_user, name='update_prof_user'),
    path('update_prof_worker', hyper.views.update_prof_worker, name='update_prof_worker'),

    path('upd_loc_worker', hyper.views.upd_loc_worker, name='upd_loc_worker'),
    path('upd_loc_user', hyper.views.upd_loc_user, name='upd_loc_user'),

    path('user_list_adm', hyper.views.user_list_adm, name='user_list_adm'),
    path('toggle_user_status_adm/<int:user_id>/', hyper.views.toggle_user_status_adm, name='toggle_user_status_adm'),

    path('workers_list_adm', hyper.views.workers_list_adm, name='workers_list_adm'),
    path('toggle_worker_status_adm/<int:user_id>/', hyper.views.toggle_worker_status_adm, name='toggle_worker_status_adm'),

    path('skill_list_adm', hyper.views.skill_list_adm, name='skill_list_adm'),
    path('add_skill_adm', hyper.views.add_skill_adm, name='add_skill_adm'),
    path('edit_skill_adm/<int:id>', hyper.views.edit_skill_adm, name='edit_skill_adm'),
    path('delete_skill_adm/<int:id>', hyper.views.delete_skill_adm, name='delete_skill_adm'),

    path('skill_list_worker', hyper.views.skill_list_worker, name='skill_list_worker'),
    path('add_skill_worker', hyper.views.add_skill_worker, name='add_skill_worker'),
    path('edit_skill_worker/<int:id>/', hyper.views.edit_skill_worker, name='edit_skill_worker'),
    path('delete_skill_worker/<int:id>/', hyper.views.delete_skill_worker, name='delete_skill_worker'),

    path('login/', hyper.views.login_view, name='login'),
    path('logout/', hyper.views.logout_view, name='logout'),

    path('admin_home', hyper.views.admin_home, name='admin_home'),
    path('user_home', hyper.views.user_home, name='user_home'),
    path('worker_home', hyper.views.worker_home, name='worker_home'),
    path('explore_services_user', hyper.views.explore_services_user, name='explore_services_user'),
    path('book_service_user/<int:skill_id>/', hyper.views.book_service_user, name='book_service_user'),
    path('my_bookings_user', hyper.views.my_bookings_user, name='my_bookings_user'),

    path('booking_chat/<int:booking_id>', hyper.views.booking_chat, name='booking_chat'),
    path('send_message/<int:booking_id>/', hyper.views.send_message, name='send_message'),
    path('get_messages/<int:booking_id>/', hyper.views.get_messages, name='get_messages'),
    path('delete_message/<int:message_id>/', hyper.views.delete_message, name='delete_message'),

    path('tasks_worker', hyper.views.tasks_worker, name='tasks_worker'),
    path('upd_book_stat_worker/<int:booking_id>', hyper.views.upd_book_stat_worker, name='upd_book_stat_worker'),

    path('add_review_user/<int:booking_id>', hyper.views.add_review_user, name='add_review_user'),
    path('reviews_worker', hyper.views.reviews_worker, name='reviews_worker'),

    path('reviews_adm', hyper.views.reviews_adm, name='reviews_adm'),
    path('delete_review_adm/<int:review_id>/', hyper.views.delete_review_adm, name='delete_review_adm'),

    path('book_notify_adm', hyper.views.book_notify_adm, name='book_notify_adm'),
    path('delete_notification_adm/<int:id>', hyper.views.delete_notification_adm, name='delete_notification_adm')
]