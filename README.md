Talatrivia

App de trivia, dockerizada, utilizando Python/django y PostgreSQL

Contenedor 1: PostgreSQL 14
Contenedor 2: alpine3.22 corriendo Python 3.14

API ADMIN
http://localhost:8000/admin/
CRUDS En panel

http://localhost:8000/api/v1/users   Crear Usuario
http://localhost:8000/api/v1/users/list Listar usuarios
http://localhost:8000/api/v1/trivias/ listar trivias
http://localhost:8000/api/v1/trivias/id/ ver trivias en especifico
http://localhost:8000/api/v1/ranking/id/ ver ranking de una trivia
http://localhost:8000/api/v1/trivias/id/join/ Unirse a una trivia
http://localhost:8000/api/v1/trivias/id/play/ / jugar la trivia (obtener preguntas)
http://localhost:8000/api/v1/trivias/id/submit/ enviar respuestas





