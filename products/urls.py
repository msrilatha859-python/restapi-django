from django.urls import path
from .views import product_list, product_detail, my_orders

urlpatterns = [
    path('', product_list)
]
from django.urls import path
from .views import product_list, product_detail, my_orders

urlpatterns = [
    path('', product_list),
    path('<int:pk>/', product_detail),
    path("my-orders/", my_orders, name="my_orders"),
]