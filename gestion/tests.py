from django.test import TestCase
from django.urls import reverse
from .models import Usuario, Clase

class GestionModelTestCase(TestCase):
    """
    Pruebas para los modelos de la app 'gestion'.
    """
    def setUp(self):
        """
        Configuración inicial para las pruebas de modelos.
        """
        self.profesor = Usuario.objects.create_user(
            username='profesor_test',
            password='password123',
            first_name='Profesor',
            last_name='Prueba',
            rol='profesor'
        )

    def test_creacion_usuario(self):
        """
        Verifica que un usuario se puede crear correctamente.
        """
        usuario = Usuario.objects.create_user(
            username='estudiante_test',
            password='password123',
            rol='estudiante'
        )
        self.assertEqual(usuario.username, 'estudiante_test')
        self.assertEqual(usuario.rol, 'estudiante')
        self.assertEqual(Usuario.objects.count(), 2)

    def test_creacion_clase(self):
        """
        Verifica que una clase se puede crear y asignar a un profesor.
        """
        clase = Clase.objects.create(
            nombre='Karate para Principiantes',
            profesor=self.profesor,
            horario='Lunes y Miércoles, 18:00',
            nivel='Principiantes'
        )
        self.assertEqual(clase.nombre, 'Karate para Principiantes')
        self.assertEqual(clase.profesor.get_full_name(), 'Profesor Prueba')
        self.assertEqual(Clase.objects.count(), 1)

class GestionViewsTestCase(TestCase):
    """
    Pruebas para las vistas de la app 'gestion'.
    """
    def test_landing_page_view(self):
        """
        Verifica que la página de inicio se carga correctamente para usuarios no autenticados.
        """
        response = self.client.get(reverse('landing_page'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'landing_page.html')
        self.assertTemplateUsed(response, 'base.html')

    def test_dashboard_redirect_sin_login(self):
        """
        Verifica que un usuario no autenticado es redirigido a la página de login
        cuando intenta acceder al dashboard.
        """
        response = self.client.get(reverse('dashboard'))
        # Debería redirigir a /accounts/login/?next=/dashboard/
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_dashboard_redirect_con_login(self):
        """
        Verifica que un usuario autenticado es redirigido correctamente desde el dashboard.
        """
        usuario = Usuario.objects.create_user(
            username='estudiante_test_2',
            password='password123',
            rol='estudiante'
        )
        self.client.login(username='estudiante_test_2', password='password123')
        
        response = self.client.get(reverse('dashboard'), follow=True)
        # El follow=True sigue la redirección
        self.assertEqual(response.status_code, 200)
        # Verifica que ha sido redirigido al dashboard de estudiante
        self.assertRedirects(response, reverse('dashboard_estudiante'))