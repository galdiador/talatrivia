from django.urls import path, include
#from . import views
from rest_framework.routers import DefaultRouter
from .views import UserListView, UserCreateView, QuestionViewSet, UserCreateView, TriviaViewSet, ranking
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

router = DefaultRouter()
router.register(r'questions', QuestionViewSet, basename='question') #CRUD para Preguntas
router.register(r'trivias', TriviaViewSet, basename='trivia')  #CRUD para trivias

urlpatterns = [
    path('v1/auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('v1/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('v1/users/list/', UserListView.as_view(), name='user_list'),
    path('v1/users/', UserCreateView.as_view(), name='user_create'),
    path('v1/ranking/<int:trivia_id>/', ranking, name='ranking'),
    path('v1/', include(router.urls)),
]
