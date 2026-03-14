from django.db import models

class Subject(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50) # Ex: 📐

    def __str__(self):
        return self.name

class Chapter(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='chapters')
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    # Aici stocăm textul Wiki cu tot cu LaTeX
    theory_content = models.TextField() 

class Exercise(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name='exercises')
    local_id = models.CharField(max_length=50) # ex: 'alg-01'
    correct_answer = models.CharField(max_length=255)
    hint_text = models.TextField()

    def __str__(self):
        return f"{self.chapter.title} - {self.local_id}"