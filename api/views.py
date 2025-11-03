from rest_framework.response import Response
from rest_framework.decorators import api_view, action, permission_classes
from rest_framework import viewsets, generics, status, permissions 
from database.models import CustomUser, Question, Option, Trivia, Participation, Answer
from .serializers import (CustomUserSerializer, CustomUserMiniSerializer, QuestionSerializer, QuestionCreateSerializer,
                          TriviaSerializer, TriviaCreateSerializer, SubmitAnswersSerializer,
                          OptionCreateSerializer,OptionSerializer)
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db import transaction

#Verificacion de tipo de usuario
class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff

#Clase para crear un usuario
class UserCreateView(generics.CreateAPIView):
    serializer_class = CustomUserSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        #Crea un usuario con una password ramdon si no es provista, El usuario deberia usar el endpoint de login para obtener un token
        serializer.save()

#Clase para listar a todos los usuarios
class UserListView(generics.ListAPIView):
    serializer_class = CustomUserSerializer
    queryset = CustomUser.objects.all()
    permission_classes = [permissions.IsAdminUser]

#Clase para listar a todas las preguntas
class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    permission_classes = [IsAdminOrReadOnly]

    def get_serializer_class(self):
        if self.action in ['create','update','partial_update']:
            return QuestionCreateSerializer
        return QuestionSerializer

class OptionViewSet(viewsets.ModelViewSet):
    """
    CRUD de opciones. Solo staff puede crear/editar; lectura pública.
    """
    queryset = Option.objects.all()
    permission_classes = [IsAdminOrReadOnly]

    def get_serializer_class(self):
        if self.action in ['create','update','partial_update']:
            return OptionCreateSerializer
        return OptionSerializer

#CRUD de trivias
class TriviaViewSet(viewsets.ModelViewSet):
    queryset = Trivia.objects.all()
    permission_classes = [IsAdminOrReadOnly]

    def get_serializer_class(self):
        if self.action in ['create','update','partial_update']:
            return TriviaCreateSerializer
        return TriviaSerializer

    #Ejecuta la union a una trivia
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def join(self, request, pk=None):
        trivia = self.get_object()
        user = request.user

    # Validar que el usuario esté asignado a la trivia
        if user not in trivia.participants.all():
            return Response(
                {"detail": "No estás autorizado para participar en esta trivia."},
                status=status.HTTP_403_FORBIDDEN
            )

        participation, created = Participation.objects.get_or_create(
            user=user, trivia=trivia
        )

        return Response({
            "status": "joined",
            "participation_id": participation.id,
            "user": user.username
        })

    # Construir el payload ocultando la dificultad y el flag de si es correcta la opcion
    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated])
    def play(self, request, pk=None):
        trivia = self.get_object()
        questions = trivia.questions.all()
        from .serializers import QuestionSerializer, OptionSerializer
        data = []
        for q in questions:
            opts = Option.objects.filter(question=q)
            data.append({
                'id': q.id,
                'text': q.text,
                'options': OptionSerializer(opts, many=True).data
            })
        return Response({"trivia": trivia.name, "questions": data})

    
    #funcion para el envio de las respuestas
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def submit(self, request, pk=None):
        """
        Payload: { "answers": [ {"question": id, "selected_option": id}, ... ] }
        Calcula el scorde basado en la dificultad: easy=1, medium=2, hard=3
        """
        trivia = self.get_object()
        user = request.user

    # Validar que el usuario esté asignado
        if user not in trivia.participants.all():
            return Response(
                {"detail": "No estás autorizado para responder esta trivia."},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = SubmitAnswersSerializer(data={'trivia_id': trivia.id, 'answers': request.data.get('answers',[])})
        serializer.is_valid(raise_exception=True)

        participation, _ = Participation.objects.get_or_create(user=request.user, trivia=trivia)
        if participation.finished:
            return Response({"detail":"Already finished"}, status=status.HTTP_400_BAD_REQUEST)

        total = 0
        with transaction.atomic():
            for a in serializer.validated_data['answers']:
                q = Question.objects.get(id=a['question'])
                selected = Option.objects.get(id=a['selected_option'])
                is_correct = selected.is_correct
                score_val = q.score_value() if is_correct else 0
                total += score_val
                Answer.objects.create(participation=participation, question=q, selected_option=selected, correct=is_correct)
            participation.score = total
            participation.finished = True
            participation.finished_at = timezone.now()
            participation.save()
        return Response({"score": total})


#Muestra el Ranking
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def ranking(request, trivia_id):
    try:
        trivia = Trivia.objects.get(id=trivia_id)
    except Trivia.DoesNotExist:
        return Response({"detail":"Trivia not found"}, status=404)
    parts = Participation.objects.filter(trivia=trivia, finished=True).order_by('-score','finished_at')[:50]
    data = []
    for p in parts:
        data.append({
            "user": CustomUserMiniSerializer(p.user).data,
            "score": p.score,
            "finished_at": p.finished_at
        })
    return Response({"trivia": trivia.name, "ranking": data})



