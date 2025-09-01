from django.urls import path
from . import views

urlpatterns = [
    path('',views.home, name='home'),
    path('process-audio', views.process_audio, name='process_audio'),
    path('translate-text', views.translate_text,name ='translate_text'),
    path('audio-process', views.audio_process ,name ='audio_process')
]