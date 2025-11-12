from django.urls import path
from . import views

app_name = 'license'

urlpatterns = [
    path('', views.license_generator, name='license_generator'),
    path('api/generate/', views.generate_license_api, name='generate_license_api'),
    path('api/validate/', views.validate_license, name='validate_license'),
]
