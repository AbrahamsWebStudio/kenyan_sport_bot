from django.contrib import admin
from .models import Team, Match, Ticket, Conversation


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'stadium', 'city', 'founded']
    search_fields = ['name', 'city']


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ['home_team',
                    'away_team', 'match_date', 'stadium', 'status']
    list_filter = ['status']
    search_fields = ['home_team__name', 'away_team__name']


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['fan_name',
                    'phone_number', 'match', 'quantity', 'total_price',
                    'payment_status']
    list_filter = ['payment_status']
    search_fields = ['fan_name', 'phone_number', 'mpesa_code']


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['phone_number', 'platform', 'timestamp']
    list_filter = ['platform']
    search_fields = ['phone_number']
