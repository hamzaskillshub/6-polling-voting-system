from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Election(models.Model):

    title = models.CharField(max_length=200)

    description = models.TextField()

    start_date = models.DateTimeField()

    end_date = models.DateTimeField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    
class Candidate(models.Model):

    election = models.ForeignKey(
        Election,
        on_delete=models.CASCADE,
        related_name="candidates"
    )

    name = models.CharField(max_length=200)

    party = models.CharField(max_length=200)

    symbol = models.CharField(max_length=100)

    manifesto = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} ({self.party})"

class Vote(models.Model):

    voter = models.ForeignKey(User,on_delete=models.CASCADE)

    election = models.ForeignKey(Election,on_delete=models.CASCADE)

    candidate = models.ForeignKey(Candidate,on_delete=models.CASCADE)

    voted_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        unique_together = ("voter", "election")

    def __str__(self):
        return f"{self.voter.username} voted for {self.candidate.name}"
    

