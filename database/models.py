from django.db import models
from django.contrib.auth.models import AbstractUser

#Customizacion de la clase User por defecto de django
class CustomUser(AbstractUser):  
    
    email = models.EmailField(unique=True)

    # Codigo para resolver problemas a la hora de migrar el modelo user por defecto al customizado
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='custom_user_set',  # Unique related_name for groups
        blank=True,
        help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',
        related_query_name='custom_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='custom_user_permissions_set',  # Unique related_name for user_permissions
        blank=True,
        help_text='Specific permissions for this user.',
        related_query_name='custom_user_permission',
    )


#Clase que define el modelo Pregunta, crea la tabla en la base de datos. Contiene todas las preguntas, texto y dificultad. 
class Question(models.Model):  
    DIFFICULTY_CHOICES = (
        ('easy','Fácil'),
        ('medium','Medio'),
        ('hard','Difícil'),
    )
    text = models.TextField()
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='easy')

    def __str__(self):
        return f"{self.text[:80]} ({self.difficulty})"

    def score_value(self):
        return {'easy':1,'medium':2,'hard':3}[self.difficulty]


#Clase que define el modelo Options, crea la tabla en la base de datos. Contiene todas las opciones de respuesta a una pregunta
class Option(models.Model):  
    question = models.ForeignKey(Question, related_name='options', on_delete=models.CASCADE)
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return f"Option for Q{self.question_id}: {self.text[:40]}"


#Clase que define el modelo trivia, crea la tabla trivia en la base de datos. Es la Union entre preguntas, y participantes. 
class Trivia(models.Model):  #
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    questions = models.ManyToManyField(Question, related_name='trivias')
    participants = models.ManyToManyField('CustomUser', through='Participation', related_name='trivias')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


#Clase que define el modelo Participation, crea la tabla en Participation en la base de datos. Asocia un jugador a una trivia y su estado.
class Participation(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    trivia = models.ForeignKey(Trivia, on_delete=models.CASCADE)
    score = models.IntegerField(default=0)
    finished = models.BooleanField(default=False)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user','trivia')

    def __str__(self):
        return f"{self.user} in {self.trivia} -> {self.score}"

#Clase que define el modelo Answer. Crea la tabla Answer en la base de datos, que guarda las respuesta de una trivia para fines de revision
class Answer(models.Model):
    participation = models.ForeignKey(Participation, related_name='answers', on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(Option, on_delete=models.CASCADE)
    correct = models.BooleanField()

    def __str__(self):
        return f"Answer by {self.participation.user} Q{self.question_id} correct={self.correct}"
    
