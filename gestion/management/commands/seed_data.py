import random
from django.core.management.base import BaseCommand
from gestion.models import Usuario, Clase, Inscripcion

class Command(BaseCommand):
    help = 'Crea datos de prueba para el sistema del dojo.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Iniciando la creación de datos de prueba...'))

        # Limpiar datos existentes para un inicio limpio
        Inscripcion.objects.all().delete()
        Clase.objects.all().delete()
        Usuario.objects.filter(is_superuser=False).delete()
        self.stdout.write(self.style.WARNING('Datos antiguos eliminados.'))

        # --- CREAR USUARIOS ---
        usuarios_creados = []
        
        # Administrativos (2)
        for i in range(1, 3):
            username = f'admin{i}'
            password = f'AdminPass{i}!'
            user, created = Usuario.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': f'Admin',
                    'last_name': f'Nistrativo {i}',
                    'email': f'admin{i}@dojo.com',
                    'rol': 'administrativo',
                    'is_staff': True
                }
            )
            if created:
                user.set_password(password)
                user.save()
            usuarios_creados.append({'rol': 'Administrativo', 'username': username, 'password': password})

        # Profesores (4)
        profesores_data = [
            ('kenshin', 'Kenshin', 'Himura', 'ProfesorPass1!'),
            ('yumi', 'Yumi', 'Komagata', 'ProfesorPass2!'),
            ('kaoru', 'Kaoru', 'Kamiya', 'ProfesorPass3!'),
            ('sanosuke', 'Sanosuke', 'Sagara', 'ProfesorPass4!')
        ]
        profesores = []
        for username, first, last, password in profesores_data:
            user, created = Usuario.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first,
                    'last_name': last,
                    'email': f'{username}@dojo.com',
                    'rol': 'profesor'
                }
            )
            if created:
                user.set_password(password)
                user.save()
            profesores.append(user)
            usuarios_creados.append({'rol': 'Profesor', 'username': username, 'password': password})

        # Estudiantes (10)
        cinturones = ['Blanco', 'Amarillo', 'Naranja', 'Verde', 'Azul', 'Marrón', 'Negro']
        estudiantes_data = [
            ('goku', 'Son', 'Goku', 'EstudiantePass1!'),
            ('vegeta', 'Vegeta', 'Prince', 'EstudiantePass2!'),
            ('gohan', 'Son', 'Gohan', 'EstudiantePass3!'),
            ('piccolo', 'Piccolo', 'Jr.', 'EstudiantePass4!'),
            ('trunks', 'Trunks', 'Brief', 'EstudiantePass5!'),
            ('krillin', 'Krillin', 'Kuririn', 'EstudiantePass6!'),
            ('bulma', 'Bulma', 'Brief', 'EstudiantePass7!'),
            ('chichi', 'Chi-Chi', 'Ox', 'EstudiantePass8!'),
            ('yamcha', 'Yamcha', 'Wolf', 'EstudiantePass9!'),
            ('tenshinhan', 'Ten', 'Shinhan', 'EstudiantePass10!')
        ]
        estudiantes = []
        for username, first, last, password in estudiantes_data:
            user, created = Usuario.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': first,
                    'last_name': last,
                    'email': f'{username}@dojo.com',
                    'rol': 'estudiante',
                    'nivel_cinturon': random.choice(cinturones)
                }
            )
            if created:
                user.set_password(password)
                user.save()
            estudiantes.append(user)
            usuarios_creados.append({'rol': f'Estudiante ({user.nivel_cinturon})', 'username': username, 'password': password})

        self.stdout.write(self.style.SUCCESS(f'{len(usuarios_creados)} usuarios creados.'))

        # --- CREAR CLASES ---
        clases_data = [
            {'nombre': 'Karate Infantil (5-8 años)', 'horario': 'Lunes y Miércoles, 17:00 - 18:00', 'nivel': 'Principiante'},
            {'nombre': 'Karate Adultos', 'horario': 'Martes y Jueves, 19:00 - 20:30', 'nivel': 'Todos los niveles'},
            {'nombre': 'Defensa Personal Avanzada', 'horario': 'Sábados, 10:00 - 12:00', 'nivel': 'Avanzado'}
        ]
        clases = []
        for data in clases_data:
            clase = Clase.objects.create(
                nombre=data['nombre'],
                profesor=random.choice(profesores),
                horario=data['horario'],
                descripcion=f"Clase de {data['nombre']} enfocada en el nivel {data['nivel']}.",
                nivel=data['nivel']
            )
            clases.append(clase)
        self.stdout.write(self.style.SUCCESS(f'{len(clases)} clases creadas.'))

        # --- INSCRIBIR ESTUDIANTES A CLASES ---
        inscripciones_count = 0
        for estudiante in estudiantes:
            # Cada estudiante se inscribe en 1 o 2 clases al azar
            num_clases = random.randint(1, 2)
            clases_a_inscribir = random.sample(clases, num_clases)
            for clase in clases_a_inscribir:
                Inscripcion.objects.get_or_create(estudiante=estudiante, clase=clase)
                inscripciones_count += 1
        self.stdout.write(self.style.SUCCESS(f'{inscripciones_count} inscripciones creadas.'))
        
        # --- GENERAR ARCHIVO DE CREDENCIALES ---
        from django.conf import settings
        credenciales_path = settings.BASE_DIR / 'credenciales.md'
        with open(credenciales_path, 'w') as f:
            f.write('# Credenciales de Acceso - Dojo S.G.\n\n')
            f.write('A continuación se listan los usuarios y contraseñas de prueba generados para el sistema.\n\n')
            f.write('| Rol                  | Usuario (username) | Contraseña         |\n')
            f.write('|----------------------|--------------------|--------------------|\n')
            for user in usuarios_creados:
                f.write(f"| {user['rol']:<20} | {user['username']:<18} | {user['password']:<18} |\n")
        self.stdout.write(self.style.SUCCESS(f'Archivo "{credenciales_path}" generado con éxito.'))

        self.stdout.write(self.style.SUCCESS('¡Proceso de siembra de datos completado!'))
