from django.contrib import admin
from .models import Usuario, Clase, Inscripcion, Pago, Examen

# 1. Configuración de Usuarios
@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('username', 'first_name', 'last_name', 'rol', 'nivel_cinturon', 'is_staff')
    list_filter = ('rol', 'is_staff', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'nivel_cinturon')
    ordering = ('rol', 'last_name')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Información Personal', {'fields': ('first_name', 'last_name', 'email', 'telefono')}),
        ('Rol y Nivel', {'fields': ('rol', 'nivel_cinturon')}),
        ('Permisos', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Fechas Importantes', {'fields': ('last_login', 'date_joined')}),
    )

# 2. Configuración de Clases
@admin.register(Clase)
class ClaseAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'profesor', 'horario')
    list_filter = ('profesor',)
    search_fields = ('nombre', 'profesor__username')

# 3. Configuración de Inscripciones
@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    list_display = ('estudiante', 'clase', 'nota_actual')
    list_filter = ('clase', 'estudiante__rol')
    search_fields = ('estudiante__username', 'clase__nombre')

# 4. Configuración de Pagos
@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ('estudiante', 'monto', 'fecha_notificacion', 'mes_correspondiente', 'status')
    list_filter = ('status', 'mes_correspondiente', 'estudiante')
    search_fields = ('estudiante__username', 'mes_correspondiente')
    date_hierarchy = 'fecha_notificacion'
    list_editable = ('status',)

# 5. Configuración de Exámenes
@admin.register(Examen)
class ExamenAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'fecha', 'nivel_requerido')
    list_filter = ('fecha', 'nivel_requerido')
    search_fields = ('nombre', 'descripcion')