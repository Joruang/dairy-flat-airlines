from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='index'),
    path('searchflights/', views.search_flights, name='search_flight'),
    path('booking/', views.book_flight, name='book_flight'),
    path('bookingconfirm/', views.confirm_booking, name='confirm_booking'),
    path('bookingsuccess/', views.booking_success, name='booking_success'),
    path('cancelbooking/', views.cancel_booking, name='cancel_booking'),

]

