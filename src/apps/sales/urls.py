from django.urls import path
from . import views

app_name = 'sales'

urlpatterns = [
    # Ventas
    path('create/', views.create_sale, name='create_sale'),
    path('list/', views.list_sales, name='list_sales'),
    path('<int:sale_id>/', views.get_sale, name='get_sale'),
    
    # Ventas por cajero
    path('cajeros/<int:vendedor_id>/ventas/', views.get_sales_by_seller, name='get_sales_by_seller'),
    
    # Productos CRUD
    path('products/create/', views.create_product, name='create_product'),
    path('products/list/', views.list_products, name='list_products'),
    path('products/<int:product_id>/', views.get_product, name='get_product'),
    path('products/<int:product_id>/update/', views.update_product, name='update_product'),
    path('products/<int:product_id>/delete/', views.delete_product, name='delete_product'),
]

