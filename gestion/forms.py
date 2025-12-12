from django import forms
from .models import Inscripcion, Pago, Usuario, Clase, Examen
from django.forms import modelformset_factory

# -----------------------------------------------------------
# 1. Formulario para la GESTIÓN DE CLASES (SuperAdmin)
# -----------------------------------------------------------
class ClaseForm(forms.ModelForm):
    """
    Formulario para crear y editar Clases.
    """
    profesor = forms.ModelChoiceField(
        queryset=Usuario.objects.filter(rol='profesor').order_by('last_name', 'first_name'),
        label="Profesor",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Clase
        fields = ['nombre', 'profesor', 'horario', 'descripcion', 'nivel']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'horario': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Lunes y Miércoles, 18:00 - 19:30'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'nivel': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Principiantes, Avanzados, Todos'}),
        }

# -----------------------------------------------------------
# 2. Formulario para el PROFESOR (Gestión de Notas)
# -----------------------------------------------------------
class NotaForm(forms.ModelForm):
    nota_actual = forms.DecimalField(
        max_digits=4,
        decimal_places=2,
        required=False,
        label="Nota",
        widget=forms.NumberInput(attrs={'step': 0.1, 'min': 0, 'max': 5, 'class': 'form-control'})
    )
    observaciones = forms.CharField(
        required=False,
        label="Observaciones",
        widget=forms.Textarea(attrs={'rows': 2, 'class': 'form-control'})
    )

    class Meta:
        model = Inscripcion
        fields = ['nota_actual', 'observaciones']


# -----------------------------------------------------------
# 3. Formulario para el ADMINISTRATIVO (Registro de Pagos)
# -----------------------------------------------------------
class PagoForm(forms.ModelForm):
    estudiante = forms.ModelChoiceField(
        queryset=Usuario.objects.filter(rol='estudiante').order_by('last_name', 'first_name'),
        label="Estudiante",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    monto = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Monto Pagado",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'})
    )

    mes_correspondiente = forms.CharField(
        max_length=50,
        label="Mes/Período Correspondiente (Ej: Diciembre 2025)",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Pago
        fields = ['estudiante', 'monto', 'mes_correspondiente']


# -----------------------------------------------------------
# 4. Formulario para el ESTUDIANTE (Notificación de Pagos)
# -----------------------------------------------------------
class NotificacionPagoForm(forms.ModelForm):
    """
    Formulario para que un estudiante notifique un pago realizado.
    """
    monto = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Monto Pagado",
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Ej: 50.00'})
    )

    mes_correspondiente = forms.CharField(
        max_length=50,
        label="Mes o Período que estás pagando",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Mensualidad Diciembre 2025'})
    )

    class Meta:
        model = Pago
        fields = ['monto', 'mes_correspondiente']

# -----------------------------------------------------------
# 5. Formulario para la gestión de niveles de usuario (Admin/Staff)
# -----------------------------------------------------------
class NivelForm(forms.ModelForm):
    """
    Formulario para editar el nivel/cinturón de un Usuario.
    """
    nivel_cinturon = forms.CharField(
        max_length=50,
        required=False,
        label="Nivel / Cinturón",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Usuario
        fields = ['nivel_cinturon']


# ----------------------------------------------------
# 6. Formset para gestionar múltiples niveles
# ----------------------------------------------------
# Creamos la base del Formset
BaseNivelFormSet = modelformset_factory(
    Usuario,
    form=NivelForm,
    extra=0, # No queremos formularios vacíos
    can_delete=False # No permitimos la eliminación de usuarios desde aquí
)

# Creamos una clase custom para filtrar solo estudiantes
class EstudianteNivelFormSet(BaseNivelFormSet):
    """
    Un Formset que se inicializa automáticamente filtrando solo estudiantes.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtra solo los usuarios con rol 'estudiante' y ordena por apellido
        self.queryset = Usuario.objects.filter(rol='estudiante').order_by('last_name', 'first_name')

# -----------------------------------------------------------
# 7. Formularios para la GESTIÓN DE ASISTENCIA (Profesor)
# -----------------------------------------------------------
class AsistenciaForm(forms.Form):
    """
    Este no es un ModelForm, sino un formulario base para construir el formset.
    """
    presente = forms.BooleanField(required=False)

# Usamos un formset para manejar la asistencia de múltiples estudiantes a la vez
AsistenciaFormSet = forms.formset_factory(AsistenciaForm, extra=0)

# -----------------------------------------------------------
# 8. Formulario para la GESTIÓN DE EXÁMENES (SuperAdmin)
# -----------------------------------------------------------
class ExamenForm(forms.ModelForm):
    """
    Formulario para crear y editar Exámenes.
    """
    fecha = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

    class Meta:
        model = Examen
        fields = ['nombre', 'fecha', 'descripcion', 'nivel_requerido']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'nivel_requerido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Cinturón Verde, Avanzados'}),
        }