from django.db import models

# Create your models here.

class College(models.Model):
    name = models.CharField(max_length=200)
    
    email_domain = models.CharField(
        max_length=200,
        unique=True
    )
    is_active = models.BooleanField(default=True)
    
    email_verification_required = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name