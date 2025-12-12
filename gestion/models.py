from django.db import models
from django.contrib.auth.models import AbstractUser

# 1. ROLES DE USUARIO (MODELO PRINCIPAL)
class Usuario(AbstractUser):
    ROLES = (
        ('estudiante', 'Estudiante'),
        ('profesor', 'Profesor'),
        ('administrativo', 'Administrativo'),
        ('admin_total', 'Administrador Total'),
    )
    rol = models.CharField(max_length=20, choices=ROLES, default='estudiante')
    telefono = models.CharField(max_length=15, blank=True, null=True)
    nivel_cinturon = models.CharField(max_length=50, blank=True, null=True, verbose_name="Cinturón/Nivel") 
    
    def get_full_name(self):
        # Asegura que el nombre completo se muestre, incluso si está incompleto
        return f"{self.first_name} {self.last_name}".strip()

# 2. GESTIÓN DE CLASES
class Clase(models.Model):
    nombre = models.CharField(max_length=100) 
    profesor = models.ForeignKey(
        Usuario, 
        on_delete=models.SET_NULL, 
        null=True, 
        limit_choices_to={'rol': 'profesor'},
        related_name='clases_impartidas'
    )
    horario = models.CharField(max_length=100) 
    descripcion = models.TextField()
    nivel = models.CharField(max_length=50, default='General') # Agregué un campo nivel por si lo necesitas más adelante

    def __str__(self):
        return f"{self.nombre} ({self.horario})"

# 3. INSCRIPCIONES Y NOTAS
class Inscripcion(models.Model):
    estudiante = models.ForeignKey(Usuario, on_delete=models.CASCADE, limit_choices_to={'rol': 'estudiante'})
    clase = models.ForeignKey(Clase, on_delete=models.CASCADE)
    
    # CAMBIO 1: nota_actual con null=True y blank=True
    nota_actual = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    
    # CAMBIO 2: observaciones con null=True y blank=True
    observaciones = models.TextField(blank=True, null=True) 
    
    class Meta:
        unique_together = ('estudiante', 'clase')

    def __str__(self):
        return f'{self.estudiante.get_full_name()} inscrito en {self.clase.nombre}'

# 4. PAGOS
class Pago(models.Model):
    STATUS_CHOICES = (
        ('pendiente', 'Pendiente de Verificación'),
        ('verificado', 'Verificado'),
    )

    estudiante = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='pagos_realizados', limit_choices_to={'rol': 'estudiante'})
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_notificacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Notificación")
    mes_correspondiente = models.CharField(max_length=50) 
    
    # El campo 'pagado' se reemplaza por 'status'
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pendiente')
    
    # Quién notificó o registró el pago (puede ser el admin o el estudiante)
    registrado_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='pagos_registrados')
    
    # Quién verificó el pago
    verificado_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='pagos_verificados', limit_choices_to={'rol__in': ['administrativo', 'admin_total']})
    
    def __str__(self):
        return f"Pago de {self.estudiante.get_full_name()} por ${self.monto} ({self.get_status_display()})"

# 5. ASISTENCIA
class Asistencia(models.Model):
    clase = models.ForeignKey(Clase, on_delete=models.CASCADE, related_name='asistencias')
    estudiante = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='asistencias', limit_choices_to={'rol': 'estudiante'})
    fecha = models.DateField()
    presente = models.BooleanField(default=False)

    class Meta:
        unique_together = ('clase', 'estudiante', 'fecha')
        ordering = ['-fecha', 'clase', 'estudiante']

    def __str__(self):
        estado = "Presente" if self.presente else "Ausente"
        return f"Asistencia de {self.estudiante.get_full_name()} a {self.clase.nombre} el {self.fecha}: {estado}"

# 6. EXÁMENES
class Examen(models.Model):
    nombre = models.CharField(max_length=150, verbose_name="Nombre del Examen")
    fecha = models.DateField()
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    nivel_requerido = models.CharField(max_length=50, blank=True, null=True, verbose_name="Nivel/Cinturón Requerido")

    class Meta:
        ordering = ['-fecha']
        verbose_name = "Examen"
        verbose_name_plural = "Exámenes"

    def __str__(self):
        return f"{self.nombre} - {self.fecha.strftime('%d/%m/%Y')}"