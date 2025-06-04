from django.db import models

class vote (models.Model):
    election = models.ForeignKey('elections.Election', on_delete=models.CASCADE)
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    voted_at = models.DateTimeField(auto_now_add=True)
    confirmation_sent = models.BooleanField(default=False)

