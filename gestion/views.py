from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import date
from django.contrib import messages
from django.forms import inlineformset_factory

from .models import Usuario, Inscripcion, Pago, Clase, Asistencia, Examen
from .forms import NotaForm, PagoForm, NivelForm, ClaseForm, AsistenciaFormSet, NotificacionPagoForm, ExamenForm


def usuario_rol_required(*roles):
    def decorator(view_func):
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.rol in roles or request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            messages.error(request, 'No tienes permiso para acceder a esta página.')
            return redirect(reverse('dashboard'))
        return wrapper
    return decorator


NotaInlineFormSet = inlineformset_factory(
    Clase,             
    Inscripcion,       
    form=NotaForm,     
    fields=('nota_actual', 'observaciones'), 
    extra=0,           
    can_delete=False
)


def landing_page(request):
    return render(request, 'landing_page.html')

@login_required
def dashboard_redirect(request):
    if request.user.rol == 'estudiante':
        return redirect('dashboard_estudiante')
    elif request.user.rol == 'profesor':
        return redirect('dashboard_profesor')
    elif request.user.rol == 'administrativo':
        return redirect('dashboard_admin_staff')
    elif request.user.rol == 'admin_total' or request.user.is_superuser:
        return redirect('dashboard_superadmin')
    return redirect('landing_page')


@login_required
@usuario_rol_required('estudiante')
def dashboard_estudiante(request):
    estudiante = request.user

    inscripciones = Inscripcion.objects.filter(estudiante=estudiante).select_related('clase').order_by('clase__nombre')
    asistencias = Asistencia.objects.filter(estudiante=estudiante).order_by('-fecha')[:5]
    ultimo_pago = Pago.objects.filter(estudiante=estudiante, status='verificado').order_by('-fecha_notificacion').first()
    examenes = Examen.objects.filter(fecha__gte=date.today()).order_by('fecha')

    context = {
        'inscripciones': inscripciones,
        'asistencias': asistencias,
        'ultimo_pago': ultimo_pago,
        'examenes': examenes,
    }
    return render(request, 'gestion/dashboard_estudiante.html', context)


@login_required
@usuario_rol_required('estudiante')
def notificar_pago_estudiante(request):
    if request.method == 'POST':
        form = NotificacionPagoForm(request.POST)
        if form.is_valid():
            pago = form.save(commit=False)
            pago.estudiante = request.user
            pago.registrado_por = request.user
            pago.status = 'pendiente'
            pago.save()
            messages.success(request, 'Tu notificación de pago ha sido enviada. Será verificada por un administrador pronto.')
            return redirect('dashboard_estudiante')
    else:
        form = NotificacionPagoForm()

    context = {
        'form': form,
        'titulo': 'Notificar un Pago'
    }
    return render(request, 'gestion/notificar_pago_form.html', context)


@login_required
@usuario_rol_required('profesor')
def dashboard_profesor(request):
    clases = Clase.objects.filter(profesor=request.user)
    context = {'clases': clases}
    return render(request, 'gestion/dashboard_profesor.html', context)


@login_required
@usuario_rol_required('administrativo', 'admin_total') 
def dashboard_admin_staff(request):
    now = timezone.now()
    total_estudiantes = Usuario.objects.filter(rol='estudiante').count()
    pagos_hoy = Pago.objects.filter(fecha_notificacion__date=now.date()).count()

    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    ingreso_total_mes = Pago.objects.filter(
        fecha_notificacion__gte=start_of_month
    ).aggregate(Sum('monto'))['monto__sum'] or 0.00
    
    context = {
        'total_estudiantes': total_estudiantes,
        'pagos_hoy': pagos_hoy,
        'ingreso_total_mes': ingreso_total_mes,
        'now': now 
    }
    
    return render(request, 'gestion/dashboard_admin_staff.html', context)


@login_required
@usuario_rol_required('admin_total')
def dashboard_superadmin(request):
    return render(request, 'gestion/dashboard_superadmin.html', {})


@login_required
@usuario_rol_required('profesor')
def gestion_notas(request, clase_id):
    clase = get_object_or_404(Clase, pk=clase_id, profesor=request.user)

    if request.method == 'POST':
        formset = NotaInlineFormSet(request.POST, request.FILES, instance=clase)
        if formset.is_valid():
            formset.save()
            messages.success(request, 'Notas actualizadas correctamente.')
            return redirect('gestion_notas', clase_id=clase.pk) 
    else:
        formset = NotaInlineFormSet(instance=clase)
    
    context = {
        'clase': clase,
        'formset': formset, 
    }
    return render(request, 'gestion/gestion_notas.html', context)


@login_required
@usuario_rol_required('admin_total', 'administrativo')
def gestionar_niveles(request):
    estudiantes = Usuario.objects.filter(rol='estudiante').order_by('last_name', 'first_name')
    estudiantes_con_forms = []

    if request.method == 'POST':
        estudiante_pk = request.POST.get('estudiante_pk')
        
        if estudiante_pk:
            try:
                estudiante_a_actualizar = Usuario.objects.get(pk=estudiante_pk)
            except Usuario.DoesNotExist:
                messages.error(request, 'Estudiante no encontrado.')
                return redirect('gestionar_niveles') 

            prefix = f'nivel-{estudiante_pk}' 
            form = NivelForm(request.POST, instance=estudiante_a_actualizar, prefix=prefix)
            
            if form.is_valid():
                form.save()
                messages.success(request, f'Nivel de {estudiante_a_actualizar.get_full_name()} actualizado.')
                return redirect('gestionar_niveles') 
            else:
                messages.error(request, 'Error al actualizar el nivel.')
        for estudiante in estudiantes:
            prefix = f'nivel-{estudiante.pk}'
            current_form = None
            
            if estudiante_pk and str(estudiante.pk) == estudiante_pk:
                current_form = form 

            if current_form is None:
                current_form = NivelForm(instance=estudiante, prefix=prefix)
                
            estudiantes_con_forms.append({'estudiante': estudiante, 'form': current_form})
        
    else: 
        for estudiante in estudiantes:
            form = NivelForm(instance=estudiante, prefix=f'nivel-{estudiante.pk}')
            estudiantes_con_forms.append({'estudiante': estudiante, 'form': form})
        
    context = {
        'estudiantes_con_forms': estudiantes_con_forms,
        'titulo': 'Gestión de Niveles'
    }
    return render(request, 'gestion/gestion_niveles.html', context)


@login_required
@usuario_rol_required('admin_total', 'administrativo')
def registrar_pago(request):
    form = PagoForm()
    
    if request.method == 'POST':
        form = PagoForm(request.POST)
        if form.is_valid():
            pago = form.save(commit=False)
            pago.registrado_por = request.user
            pago.verificado_por = request.user 
            pago.status = 'verificado'
            pago.save()
            messages.success(request, 'El pago ha sido registrado y verificado exitosamente.')
            return redirect('historial_pagos')
        else:
            messages.error(request, 'Error al registrar el pago. Revisa los datos.')
    
    context = {'form': form,
               'titulo': 'Registrar Nuevo Pago'}
    return render(request, 'gestion/registrar_pago.html', context)

@login_required
@usuario_rol_required('admin_total', 'administrativo')
def verificar_pago(request, pago_id):
    pago = get_object_or_404(Pago, pk=pago_id)
    if pago.status == 'pendiente':
        pago.status = 'verificado'
        pago.verificado_por = request.user
        pago.save()
        messages.success(request, f'El pago de {pago.estudiante.get_full_name()} ha sido verificado.')
    else:
        messages.warning(request, 'Este pago ya había sido verificado anteriormente.')
    
    return redirect('historial_pagos')


@login_required
@usuario_rol_required('admin_total', 'administrativo')
def historial_pagos(request):
    pagos = Pago.objects.all().select_related('estudiante', 'registrado_por', 'verificado_por').order_by('-fecha_notificacion')
    
    context = {
        'pagos': pagos,
        'titulo': "Historial Completo de Pagos"
    }
    return render(request, 'gestion/historial_pagos.html', context)


@login_required
@usuario_rol_required('admin_total')
def gestionar_horarios_clases(request):
    """
    Lista todas las clases y proporciona enlaces para crear, editar y eliminar.
    """
    clases = Clase.objects.all().select_related('profesor').order_by('horario')
    context = {
        'titulo': 'Gestión de Horarios y Clases',
        'clases': clases
    }
    return render(request, 'gestion/gestion_horarios_clases.html', context)

@login_required
@usuario_rol_required('admin_total')
def crear_clase(request):
    """
    Muestra un formulario para crear una nueva clase.
    """
    if request.method == 'POST':
        form = ClaseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'La clase ha sido creada exitosamente.')
            return redirect('gestionar_horarios_clases')
        else:
            messages.error(request, 'Error al crear la clase. Revisa los datos.')
    else:
        form = ClaseForm()
    
    context = {
        'titulo': 'Crear Nueva Clase',
        'form': form
    }
    return render(request, 'gestion/clase_form.html', context)

@login_required
@usuario_rol_required('admin_total')
def editar_clase(request, clase_id):
    """
    Muestra un formulario para editar una clase existente.
    """
    clase = get_object_or_404(Clase, pk=clase_id)
    if request.method == 'POST':
        form = ClaseForm(request.POST, instance=clase)
        if form.is_valid():
            form.save()
            messages.success(request, 'La clase ha sido actualizada exitosamente.')
            return redirect('gestionar_horarios_clases')
        else:
            messages.error(request, 'Error al actualizar la clase. Revisa los datos.')
    else:
        form = ClaseForm(instance=clase)

    context = {
        'titulo': f'Editar Clase: {clase.nombre}',
        'form': form,
        'clase': clase
    }
    return render(request, 'gestion/clase_form.html', context)

@login_required
@usuario_rol_required('admin_total')
def eliminar_clase(request, clase_id):
    """
    Muestra una confirmación y elimina la clase.
    """
    clase = get_object_or_404(Clase, pk=clase_id)
    if request.method == 'POST':
        clase.delete()
        messages.success(request, 'La clase ha sido eliminada exitosamente.')
        return redirect('gestionar_horarios_clases')
    
    context = {
        'titulo': f'Confirmar Eliminación de Clase',
        'clase': clase
    }
    return render(request, 'gestion/clase_confirm_delete.html', context)


@login_required
@usuario_rol_required('admin_total')
def ver_asistencia(request):
    """
    Muestra un reporte de asistencia con filtros por clase, estudiante y fecha.
    La lógica ha sido robustecida para manejar correctamente los filtros vacíos.
    """
    asistencias = Asistencia.objects.all().select_related('clase', 'estudiante')

    clase_id = request.GET.get('clase_id', '').strip()
    estudiante_id = request.GET.get('estudiante_id', '').strip()
    fecha_inicio = request.GET.get('fecha_inicio', '').strip()
    fecha_fin = request.GET.get('fecha_fin', '').strip()

    if clase_id:
        asistencias = asistencias.filter(clase_id=clase_id)
    if estudiante_id:
        asistencias = asistencias.filter(estudiante_id=estudiante_id)
    if fecha_inicio:
        asistencias = asistencias.filter(fecha__gte=fecha_inicio)
    if fecha_fin:
        asistencias = asistencias.filter(fecha__lte=fecha_fin)

    clases = Clase.objects.all().order_by('nombre')
    estudiantes = Usuario.objects.filter(rol='estudiante').order_by('last_name', 'first_name')

    context = {
        'titulo': 'Reporte de Asistencia',
        'asistencias': asistencias,
        'clases': clases,
        'estudiantes': estudiantes,
        'filtros': request.GET
    }
    return render(request, 'gestion/ver_asistencia.html', context)


@login_required
@usuario_rol_required('profesor')
def tomar_asistencia(request, clase_id):
    clase = get_object_or_404(Clase, pk=clase_id, profesor=request.user)
    
    fecha_str = request.GET.get('fecha', date.today().isoformat())
    try:
        fecha = date.fromisoformat(fecha_str)
    except ValueError:
        fecha = date.today()

    inscripciones = Inscripcion.objects.filter(clase=clase).select_related('estudiante').order_by('estudiante__last_name')
    estudiantes = [insc.estudiante for insc in inscripciones]

    initial_data = []
    for estudiante in estudiantes:
        asistencia_existente = Asistencia.objects.filter(clase=clase, estudiante=estudiante, fecha=fecha).first()
        initial_data.append({'presente': asistencia_existente.presente if asistencia_existente else False})

    if request.method == 'POST':
        formset = AsistenciaFormSet(request.POST)
        if formset.is_valid():
            for i, form in enumerate(formset):
                estudiante = estudiantes[i]
                presente = form.cleaned_data.get('presente', False)
                
                Asistencia.objects.update_or_create(
                    clase=clase,
                    estudiante=estudiante,
                    fecha=fecha,
                    defaults={'presente': presente}
                )
            
            messages.success(request, f"Asistencia para el {fecha.strftime('%d/%m/%Y')} guardada correctamente.")
            return redirect('tomar_asistencia', clase_id=clase.id)
        else:
            messages.error(request, 'Error al guardar la asistencia.')
    else:
        formset = AsistenciaFormSet(initial=initial_data)

    estudiantes_con_forms = zip(estudiantes, formset)

    context = {
        'clase': clase,
        'fecha': fecha,
        'formset': formset,
        'estudiantes_con_forms': estudiantes_con_forms,
        'titulo': f'Tomar Asistencia - {clase.nombre}'
    }
    return render(request, 'gestion/tomar_asistencia.html', context)


@login_required
@usuario_rol_required('admin_total')
def gestionar_examenes(request):
    examenes = Examen.objects.all()
    context = {
        'examenes': examenes,
        'titulo': 'Gestión de Exámenes'
    }
    return render(request, 'gestion/gestionar_examenes.html', context)

@login_required
@usuario_rol_required('admin_total')
def crear_examen(request):
    if request.method == 'POST':
        form = ExamenForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'El examen ha sido creado exitosamente.')
            return redirect('gestionar_examenes')
        else:
            messages.error(request, 'Error al crear el examen. Revisa los datos.')
    else:
        form = ExamenForm()
    
    context = {
        'form': form,
        'titulo': 'Programar Nuevo Examen'
    }
    return render(request, 'gestion/examen_form.html', context)

@login_required
@usuario_rol_required('admin_total')
def editar_examen(request, examen_id):
    examen = get_object_or_404(Examen, pk=examen_id)
    if request.method == 'POST':
        form = ExamenForm(request.POST, instance=examen)
        if form.is_valid():
            form.save()
            messages.success(request, 'El examen ha sido actualizado exitosamente.')
            return redirect('gestionar_examenes')
        else:
            messages.error(request, 'Error al actualizar el examen. Revisa los datos.')
    else:
        form = ExamenForm(instance=examen)

    context = {
        'form': form,
        'titulo': f'Editar Examen: {examen.nombre}'
    }
    return render(request, 'gestion/examen_form.html', context)

@login_required
@usuario_rol_required('admin_total')
def eliminar_examen(request, examen_id):
    examen = get_object_or_404(Examen, pk=examen_id)
    if request.method == 'POST':
        examen.delete()
        messages.success(request, 'El examen ha sido eliminado exitosamente.')
        return redirect('gestionar_examenes')
    
    context = {
        'examen': examen,
        'titulo': 'Confirmar Eliminación de Examen'
    }
    return render(request, 'gestion/examen_confirm_delete.html', context)