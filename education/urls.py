from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    # Rutele fixe trebuie să fie MEREU deasupra celor cu <slug>
    path('start-test/', views.start_test, name='start_test'),
    path('submit-test/', views.submit_test, name='submit_test'),
    # Aceasta trebuie să fie ultima, altfel va crede că "start-test" este un slug de materie
    path('<slug:subject_slug>/', views.index, name='subject_detail'),
]