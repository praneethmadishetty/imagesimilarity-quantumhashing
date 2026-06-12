from django.db import models

# Create your models here.
class SimilarityHistory(models.Model):

    query_image=models.CharField(max_length=255)

    folder_name=models.CharField(max_length=255)

    date=models.DateTimeField(auto_now_add=True)

from django.db import models

class SimilarityHistory(models.Model):

    query_image = models.CharField(max_length=255)
    folder_name = models.CharField(max_length=255)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.folder_name