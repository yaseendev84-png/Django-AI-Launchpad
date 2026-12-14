from django.urls import path
from . import views

app_name = 'launchpad'
urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('create/', views.create_campaign, name='create'),
    path('campaign/<int:pk>/', views.campaign_detail, name='detail'),
    path('campaign/<int:pk>/publish/', views.publish_campaign, name='publish'),
    path('preview/<slug:slug>/', views.landing_page, name='preview'),
    path('preview/<slug:slug>/inquiry/', views.submit_inquiry, name='inquiry'),
]
