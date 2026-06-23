from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .bot_engine import process_message
import json
from django.shortcuts import render
from .models import Team, Match, Ticket, Conversation


@csrf_exempt
def whatsapp_webhook(request):
    if request.method == 'POST':
        try:
            body = request.POST.get('Body', '')
            phone = request.POST.get('From', '')
            response_text = process_message(phone, body, platform='whatsapp')
            return HttpResponse(
                f'<?xml version="1.0" encoding="UTF-8"?>'
                f'<Response><Message>{response_text}</Message></Response>',
                content_type='text/xml'
            )
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'status': 'WhatsApp webhook active'})


@csrf_exempt
def telegram_webhook(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message = data.get('message', {})
            text = message.get('text', '')
            chat_id = str(message.get('chat', {}).get('id', ''))
            response_text = process_message(chat_id, text, platform='telegram')
            return JsonResponse({
                'method': 'sendMessage',
                'chat_id': chat_id,
                'text': response_text,
                'parse_mode': 'Markdown'
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'status': 'Telegram webhook active'})


@csrf_exempt
def test_bot(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        message = data.get('message', '')
        phone = data.get('phone', '+254700000000')
        response = process_message(phone, message, platform='web')
        return JsonResponse({'response': response})
    return JsonResponse(
        {'status': 'Bot is running! Send a POST request to test.'})


def index(request):
    teams = Team.objects.all()
    upcoming_matches = Match.objects.filter(
        status='upcoming'
    ).order_by('match_date')[:4]
    return render(request, 'bot/index.html', {
        'teams': teams,
        'upcoming_matches': upcoming_matches,
    })


def chat_ui(request):
    return render(request, 'bot/chat.html')


def tickets(request):
    upcoming_matches = Match.objects.filter(
        status='upcoming'
    ).order_by('match_date')
    return render(request, 'bot/tickets.html', {
        'upcoming_matches': upcoming_matches,
    })