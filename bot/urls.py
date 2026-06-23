from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('chat/', views.chat_ui, name='chat_ui'),
    path('tickets/', views.tickets, name='tickets'),
    path('whatsapp/', views.whatsapp_webhook, name='whatsapp_webhook'),
    path('telegram/', views.telegram_webhook, name='telegram_webhook'),
    path('test/', views.test_bot, name='test_bot'),
]