from .models import Team, Match, Ticket, Conversation
from datetime import datetime


def get_team_info(team_name):
    try:
        team = Team.objects.get(name__icontains=team_name)
        matches = Match.objects.filter(
            home_team=team, status='upcoming'
        ).order_by('match_date').first()

        info = f"⚽ *{team.name}*\n"
        info += f"🏟️ Stadium: {team.stadium}\n"
        info += f"📍 City: {team.city}\n"
        info += f"📅 Founded: {team.founded}\n"

        if matches:
            info += f"\n🔜 Next Match: vs {matches.away_team.name}\n"
            info += f"📆 Date: {matches.match_date.strftime('%d %b %Y %H:%M')}\n"
            info += f"🏟️ Venue: {matches.stadium}\n"
            info += f"🎟️ Ticket Price: KES {matches.ticket_price}"
        return info
    except Team.DoesNotExist:
        return None


def get_live_scores():
    live_matches = Match.objects.filter(status='live')
    if not live_matches:
        return "⚽ No live matches right now. Check back later!"

    response = "🔴 *LIVE SCORES*\n\n"
    for match in live_matches:
        response += f"⚽ {match.home_team.name} {match.home_score} - {match.away_score} {match.away_team.name}\n"
        response += f"🏟️ {match.stadium}\n\n"
    return response


def get_upcoming_matches():
    matches = Match.objects.filter(
        status='upcoming'
    ).order_by('match_date')[:5]

    if not matches:
        return "📅 No upcoming matches scheduled yet."

    response = "📅 *UPCOMING KPL MATCHES*\n\n"
    for match in matches:
        response += f"⚽ {match.home_team.name} vs {match.away_team.name}\n"
        response += f"📆 {match.match_date.strftime('%d %b %Y — %H:%M')}\n"
        response += f"🏟️ {match.stadium}\n"
        response += f"🎟️ KES {match.ticket_price}\n\n"
    return response


def book_ticket(phone_number, match_id, fan_name, quantity=1):
    try:
        match = Match.objects.get(id=match_id)
        total = match.ticket_price * quantity
        ticket = Ticket.objects.create(
            match=match,
            fan_name=fan_name,
            phone_number=phone_number,
            quantity=quantity,
            total_price=total,
            payment_status='pending'
        )
        response = f"🎟️ *TICKET BOOKING CONFIRMED*\n\n"
        response += f"👤 Name: {fan_name}\n"
        response += f"⚽ Match: {match.home_team.name} vs {match.away_team.name}\n"
        response += f"📆 Date: {match.match_date.strftime('%d %b %Y %H:%M')}\n"
        response += f"🎫 Tickets: {quantity}\n"
        response += f"💰 Total: KES {total}\n\n"
        response += f"📲 *Send KES {total} to M-Pesa:*\n"
        response += f"Paybill: 522533\n"
        response += f"Account: SPORTBOT{ticket.id}\n\n"
        response += f"Reply with your M-Pesa code to confirm payment ✅"
        return response
    except Match.DoesNotExist:
        return "❌ Match not found. Please try again."


def confirm_payment(phone_number, mpesa_code):
    ticket = Ticket.objects.filter(
        phone_number=phone_number,
        payment_status='pending'
    ).last()

    if ticket:
        ticket.mpesa_code = mpesa_code
        ticket.payment_status = 'paid'
        ticket.save()
        return f"✅ *PAYMENT CONFIRMED!*\n\nYour ticket for {ticket.match.home_team.name} vs {ticket.match.away_team.name} is confirmed!\n🎟️ Booking Ref: SPORTBOT{ticket.id}\n\nEnjoy the match! 🏟️⚽"
    return "❌ No pending booking found for your number."


def save_conversation(phone_number, platform, message, response):
    Conversation.objects.create(
        phone_number=phone_number,
        platform=platform,
        message=message,
        response=response
    )


def process_message(phone_number, message, platform='whatsapp'):
    message = message.strip().lower()
    response = ""

    # Main menu
    if any(word in message for word in ['hi', 'hello', 'hey', 'start', 'menu']):
        response = (
            "👋 *Welcome to Kenya Sport Bot!* ⚽🇰🇪\n\n"
            "I am your official KPL assistant. Here is what I can do:\n\n"
            "1️⃣ *SCORES* — Live match scores\n"
            "2️⃣ *MATCHES* — Upcoming fixtures\n"
            "3️⃣ *TEAMS* — Team info (e.g. cGor Mahia)\n"
            "4️⃣ *TICKETS* — Book match tickets\n\n"
            "Just type any option or team name to get started! 🏆"
        )

    elif message.startswith('book '):
        parts = message.split(' ', 2)
        if len(parts) >= 3:
            try:
                match_key = int(parts[1])
                fan_name = parts[2].title()

                # Prefer direct match id, fallback to ordinal from upcoming list
                match = Match.objects.filter(id=match_key, status='upcoming').first()
                if not match:
                    upcoming = list(Match.objects.filter(status='upcoming').order_by('match_date')[:10])
                    if 1 <= match_key <= len(upcoming):
                        match = upcoming[match_key - 1]

                if match:
                    response = book_ticket(phone_number, match.id, fan_name)
                else:
                    response = "❌ Match not found. Use BOOK [id] or BOOK [number] + name."
            except ValueError:
                response = "❌ Invalid match number or id. Try: *BOOK 1 John Kamau*"
        else:
            response = "❌ Please include your name. Try: *BOOK 1 John Kamau*"

    elif message in ['1', 'scores', 'score', 'live']:
        response = get_live_scores()

    elif message in ['2', 'match', 'matches', 'fixture', 'upcoming']:
        response = get_upcoming_matches()

    elif message in ['3', 'gor', 'leopards', 'afc', 'bandari', 'tusker', 'team']:
        for team_name in ['gor', 'leopards', 'bandari', 'tusker']:
            if team_name in message:
                response = get_team_info(team_name)
                break
        if not response:
            response = (
                "⚽ *KPL TEAMS*\n\n"
                "Type a team name to get info:\n"
                "• Gor Mahia\n"
                "• AFC Leopards\n"
                "• Bandari FC\n"
                "• Tusker FC"
            )

    elif message.startswith('book '):
        parts = message.split(' ', 2)
        if len(parts) >= 3:
            try:
                match_key = int(parts[1])
                fan_name = parts[2].title()

                # Prefer direct match id, fallback to ordinal from upcoming list
                match = Match.objects.filter(id=match_key, status='upcoming').first()
                if not match:
                    upcoming = list(Match.objects.filter(status='upcoming').order_by('match_date')[:10])
                    if 1 <= match_key <= len(upcoming):
                        match = upcoming[match_key - 1]

                if match:
                    response = book_ticket(phone_number, match.id, fan_name)
                else:
                    response = "❌ Match not found. Use BOOK [id] or BOOK [number] + name."
            except ValueError:
                response = "❌ Invalid match number or id. Try: *BOOK 1 John Kamau*"
        else:
            response = "❌ Please include your name. Try: *BOOK 1 John Kamau*"

    elif any(word in message for word in ['ticket', 'buy', '4']):
        matches = Match.objects.filter(status='upcoming').order_by('match_date')[:3]
        if matches:
            response = "🎟️ *BOOK A TICKET*\n\nUpcoming matches:\n\n"
            for i, match in enumerate(matches, 1):
                response += f"{i}. {match.home_team.name} vs {match.away_team.name}\n"
                response += f"   📆 {match.match_date.strftime('%d %b %Y')}\n"
                response += f"   💰 KES {match.ticket_price}\n\n"
            response += "Reply with: *BOOK [match number] [your name]*\nExample: BOOK 1 John Kamau"
        else:
            response = "😔 No upcoming matches available for booking yet."

        parts = message.split(' ', 2)
        if len(parts) >= 3:
            try:
                match_number = int(parts[1])
                fan_name = parts[2].title()
                matches = list(Match.objects.filter(
                    status='upcoming'
                ).order_by('match_date')[:3])
                match = matches[match_number - 1]
                response = book_ticket(phone_number, match.id, fan_name)
            except (ValueError, IndexError):
                response = "❌ Invalid format. Try: *BOOK 1 John Kamau*"
        else:
            response = "❌ Please include your name. Try: *BOOK 1 John Kamau*"

    elif len(message) >= 8 and message.replace(' ', '').isalnum():
        response = confirm_payment(phone_number, message.upper())

    else:
        response = (
            "🤔 I didn't understand that.\n\n"
            "Type *MENU* to see what I can do, or try:\n"
            "• *SCORES* — live scores\n"
            "• *MATCHES* — fixtures\n"
            "• *Gor Mahia* — team info\n"
            "• *TICKETS* — book a ticket"
        )

    save_conversation(phone_number, platform, message, response)
    return response
