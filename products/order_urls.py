from django.urls import path
from .views import create_order, simulate_payment, my_orders

urlpatterns = [
    path('', create_order, name='create_order'),
    path('<int:order_id>/simulate-payment/', simulate_payment, name='simulate_payment'),
    path('my-orders/', my_orders, name='my_orders'),
]