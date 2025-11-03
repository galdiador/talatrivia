from django.contrib import admin
from database.models import CustomUser, Question, Option, Trivia, Participation, Answer
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

@admin.register(CustomUser)
class UserAdmin(BaseUserAdmin):
    pass

class OptionInline(admin.TabularInline):
    model = Option
    extra = 0

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    inlines = [OptionInline]

admin.site.register(Trivia)
admin.site.register(Participation)
admin.site.register(Answer)