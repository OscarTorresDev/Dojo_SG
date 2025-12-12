# core/urls.py

from django.contrib import admin
from django.urls import path, include
from gestion import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Panel de control total
    path('admin/', admin.site.urls),
    
    # URL Raíz
    # 🚨 CORRECCIÓN: Aseguramos que el nombre de la URL de inicio sea 'landing_page' 
    path('', views.landing_page, name='landing_page'),
    
    # Autenticación (Django Auth)
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Redirección General
    path('dashboard/', views.dashboard_redirect, name='dashboard'),
    
    # Dashboards Específicos
    path('dashboard/estudiante/', views.dashboard_estudiante, name='dashboard_estudiante'),
    path('dashboard/estudiante/notificar-pago/', views.notificar_pago_estudiante, name='notificar_pago_estudiante'),
    path('dashboard/profesor/', views.dashboard_profesor, name='dashboard_profesor'),
    path('dashboard/administrativo/', views.dashboard_admin_staff, name='dashboard_admin_staff'),
    path('dashboard/superadmin/', views.dashboard_superadmin, name='dashboard_superadmin'), 
    
    # Gestión del Profesor
    path('clase/<int:clase_id>/notas/', views.gestion_notas, name='gestion_notas'),
    path('clase/<int:clase_id>/asistencia/', views.tomar_asistencia, name='tomar_asistencia'),
    
    # Gestión del Administrativo (Existentes)
    path('pagos/registrar/', views.registrar_pago, name='registrar_pago'), 
    path('pagos/historial/', views.historial_pagos, name='historial_pagos'),
    path('pagos/verificar/<int:pago_id>/', views.verificar_pago, name='verificar_pago'),
    path('gestion/niveles/', views.gestionar_niveles, name='gestionar_niveles'),

    # 🚨 CORRECCIÓN/ADICIÓN: URLs para botones del Admin Staff
    path('gestion/horarios-clases/', views.gestionar_horarios_clases, name='gestionar_horarios_clases'),
    path('gestion/clases/crear/', views.crear_clase, name='crear_clase'),
    path('gestion/clases/editar/<int:clase_id>/', views.editar_clase, name='editar_clase'),
    path('gestion/clases/eliminar/<int:clase_id>/', views.eliminar_clase, name='eliminar_clase'),
    path('gestion/asistencia/', views.ver_asistencia, name='ver_asistencia'),
    path('gestion/examenes/', views.gestionar_examenes, name='gestionar_examenes'),
    path('gestion/examenes/crear/', views.crear_examen, name='crear_examen'),
    path('gestion/examenes/editar/<int:examen_id>/', views.editar_examen, name='editar_examen'),
    path('gestion/examenes/eliminar/<int:examen_id>/', views.eliminar_examen, name='eliminar_examen'),
    
    path('accounts/', include('django.contrib.auth.urls')), 
]