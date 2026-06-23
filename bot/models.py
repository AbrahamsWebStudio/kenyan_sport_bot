from django.db import models


class Team(models.Model):
    name = models.CharField(max_length=100)
    stadium = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    founded = models.IntegerField()
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Match(models.Model):
    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('live', 'Live'),
        ('finished', 'Finished'),
    ]
    home_team = models.ForeignKey(Team, on_delete=models.CASCADE,
                                  related_name='home_matches')
    away_team = models.ForeignKey(Team, on_delete=models.CASCADE,
                                  related_name='away_matches')
    match_date = models.DateTimeField()
    stadium = models.CharField(max_length=100)
    home_score = models.IntegerField(default=0)
    away_score = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES,
                              default='upcoming')
    ticket_price = models.DecimalField(max_digits=8, decimal_places=2,
                                       default=500.00)

    def __str__(self):
        return f"{self.home_team} vs {self.away_team} — {self.match_date.strftime('%d %b %Y')}"


class Ticket(models.Model):
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]
    match = models.ForeignKey(Match, on_delete=models.CASCADE,
                              related_name='tickets')
    fan_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    quantity = models.IntegerField(default=1)
    total_price = models.DecimalField(max_digits=8, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS,
                                      default='pending')
    mpesa_code = models.CharField(max_length=50, blank=True)
    booked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.fan_name} — {self.match} x{self.quantity}"


class Conversation(models.Model):
    phone_number = models.CharField(max_length=20)
    platform = models.CharField(max_length=20, default='whatsapp')
    message = models.TextField()
    response = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.phone_number}@ {self.timestamp.strftime('%d %b %Y %H:%M')}"