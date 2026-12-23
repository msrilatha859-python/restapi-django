from django.contrib import admin
from django.urls import path, include
from products.views import home, register_user
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),

    path('api/products/', include('products.urls')),
    path('api/orders/', include('products.order_urls')),

    path('api/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('api/register/', register_user, name='register')

]