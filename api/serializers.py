from django.contrib.auth import get_user_model
from rest_framework import serializers
from database.models import CustomUser, Question, Option, Trivia, Participation, Answer
from django.db import transaction


CustomUser = get_user_model()  #para poder usar el cifrado hacer uso del modelo de autenticacion de django

#Clase que permite manejar los datos del modelo Customuser 
class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id','username','first_name','last_name','email','password']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = CustomUser(**validated_data)
        user.set_password(password)  # 🔒 encripta la contraseña usando el sistema de Django
        user.save()
        return user

#Clase que permite manejar los datos del modelo CustomUser de forma reducida, para evitar mostrar password o datos sensibles
class CustomUserMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email']

#Clase que permite manejar los datos de las opciones para visualizacion
class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ['id','text']  # se deja afuera si es la opcion correcta


#Clase que permite manejar los datos para la creacion de opciones
class OptionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ['id','text','is_correct']


#Clase que permite manejar los datos del modelo de preguntas para visualizacion
class QuestionSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True, read_only=True)
    class Meta:
        model = Question
        fields = ['id','text','difficulty','options']


#Clase que permite el manejo de datos para la creacion y actualizacion de preguntas
class QuestionCreateSerializer(serializers.ModelSerializer):
    options = OptionCreateSerializer(many=True)

    class Meta:
        model = Question
        fields = ['id','text','difficulty','options']

    def validate_options(self, value):
        """
        Asegurar exactamente 1 opción con is_correct=True
        """
        correct_count = sum(1 for opt in value if opt.get('is_correct'))
        if correct_count != 1:
            raise serializers.ValidationError("Debe existir exactamente UNA opción marcada como correcta.")
        return value

    def create(self, validated_data):
        opts = validated_data.pop('options')
        q = Question.objects.create(**validated_data)
        for o in opts:
            Option.objects.create(question=q, **o)
        return q

    def update(self, instance, validated_data):
        opts = validated_data.pop('options', None)
        instance.text = validated_data.get('text', instance.text)
        instance.difficulty = validated_data.get('difficulty', instance.difficulty)
        instance.save()
        if opts is not None:
            # Reemplazamos opciones (simple strategy)
            instance.options.all().delete()
            for o in opts:
                Option.objects.create(question=instance, **o)
        return instance


#Clase que permite el manejo de datos para la visualizacion de trivias
class TriviaSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    participants = CustomUserMiniSerializer(many=True, read_only=True)
    class Meta:
        model = Trivia
        fields = ['id','name','description','questions','participants','created_at']


#clase que permite el manejo de datos para la creacion y actualizacion de trivias 
class TriviaCreateSerializer(serializers.ModelSerializer):
    question_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True
    )
    user_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True
    )

    class Meta:
        model = Trivia
        fields = ['id', 'name', 'description', 'question_ids', 'user_ids']

    def create(self, validated_data):
        qids = validated_data.pop('question_ids', [])
        uids = validated_data.pop('user_ids', [])
        trivia = Trivia.objects.create(**validated_data)
        trivia.questions.set(qids)
        trivia.participants.set(uids)  # asigna los usuarios
        return trivia

    def update(self, instance, validated_data):
        qids = validated_data.pop('question_ids', None)
        uids = validated_data.pop('user_ids', None)
        instance.name = validated_data.get('name', instance.name)
        instance.description = validated_data.get('description', instance.description)
        instance.save()
        if qids is not None:
            instance.questions.set(qids)
        if uids is not None:
            instance.participants.set(uids)
        return instance


#clase que permite el manejo del envio de respuestas
class AnswerSubmitSerializer(serializers.Serializer):
    question = serializers.IntegerField()
    selected_option = serializers.IntegerField()


class SubmitAnswersSerializer(serializers.Serializer):
    trivia_id = serializers.IntegerField()
    answers = AnswerSubmitSerializer(many=True)

    def validate(self, data):
        # Se asegura que las preguntas pertenezcan a la trivia y que la trivia exista
        from database.models import Trivia, Question
        trivia = Trivia.objects.filter(id=data['trivia_id']).first()
        if not trivia:
            raise serializers.ValidationError("Trivia no encontrada")
        qids = set(trivia.questions.values_list('id', flat=True))
        for a in data['answers']:
            if a['question'] not in qids:
                raise serializers.ValidationError(f"La pregunta {a['question']} no esta en la trivia")
        return data