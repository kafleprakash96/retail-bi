"""
URL configuration for analytics app
"""
from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload_csv, name='upload'),
    path('dashboard/<int:csv_id>/', views.dashboard, name='dashboard'),
    path('charts/<int:csv_id>/', views.charts_view, name='charts'),
    path('metrics/<int:csv_id>/', views.metrics_view, name='metrics'),
    path('ml-forecast/<int:csv_id>/', views.ml_forecast_view, name='ml_forecast'),
    path('comprehensive/<int:csv_id>/', views.comprehensive_retail_dashboard, name='comprehensive_dashboard'),
    path('download-chart/<int:csv_id>/<str:chart_type>/', views.download_chart, name='download_chart'),
]
