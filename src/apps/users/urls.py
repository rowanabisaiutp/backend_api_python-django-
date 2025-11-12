from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('login/', views.user_login, name='user_login'),
    path('cajeros/login/', views.cajero_login, name='cajero_login'),
    path('logout/', views.user_logout, name='user_logout'),
    path('refresh/', views.refresh_token, name='refresh_token'),
    path('admin/register/', views.admin_register, name='admin_register'),
    path('admin/profile/', views.admin_profile, name='admin_profile'),
    path('test/license/', views.test_license_generation, name='test_license_generation'),
    path('verify/license/', views.verify_license, name='verify_license'),
    path('activate/pos/', views.activate_pos, name='activate_pos'),
    # Cajeros CRUD
    path('cajeros/create/', views.create_cajero, name='create_cajero'),
    path('cajeros/list/', views.list_cajeros, name='list_cajeros'),
    path('cajeros/my/', views.get_my_cajeros, name='get_my_cajeros'),
    path('cajeros/list-by-tipo-tienda/', views.get_cajeros_by_tipo_tienda, name='get_cajeros_by_tipo_tienda'),
    path('cajeros/<int:cajero_id>/', views.get_cajero, name='get_cajero'),
    path('cajeros/<int:cajero_id>/update/', views.update_cajero, name='update_cajero'),
    path('cajeros/<int:cajero_id>/tipo-tienda/', views.get_cajero_tipo_tienda, name='get_cajero_tipo_tienda'),
    path('cajeros/<int:cajero_id>/tipo-tienda/update/', views.update_cajero_tipo_tienda, name='update_cajero_tipo_tienda'),
    path('cajeros/<int:cajero_id>/delete/', views.delete_cajero, name='delete_cajero'),
    # Users CRUD
    path('list/', views.list_users, name='list_users'),
    path('<int:user_id>/', views.get_user_by_id, name='get_user_by_id'),
    path('<int:user_id>/update/', views.update_user, name='update_user'),
    path('<int:user_id>/delete/', views.delete_user, name='delete_user'),
]
