from django.db import models

# Create your models here.

class CodeExecution(models.Model):
    lang_choice = (
        ('python', 'Python'),
        ('javascript', 'JavaScript')
    )
    code = models.TextField()
    lang = models.CharField(max_length=10, choices= lang_choice)
    output = models.TextField(blank= True, null=True)
    steps = models.TextField(blank=True, null= True)
    variables = models.JSONField(blank= True, null= True)
    explaination = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add= True)
    complexity= models.CharField(max_length=100,null=True,blank=True)