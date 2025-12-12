# Sistema de Gestión de Dojo

Este proyecto es un sistema de gestión integral para un dojo (escuela de artes marciales) desarrollado con Django. Permite la administración de usuarios con diferentes roles (Estudiante, Profesor, Administrativo, Administrador Total), clases, inscripciones, pagos y seguimiento de asistencia.

## Características Principales:

*   **Gestión de Usuarios:** Creación y gestión de usuarios con roles específicos.
*   **Gestión de Clases:** CRUD completo para crear, editar, ver y eliminar clases.
*   **Gestión de Notas:** Los profesores pueden registrar y gestionar las notas de los estudiantes por clase.
*   **Gestión de Pagos:** Registro y seguimiento de los pagos realizados por los estudiantes.
*   **Gestión de Asistencia:** Los profesores pueden tomar asistencia y los administradores pueden ver reportes detallados.
*   **Paneles Personalizados:** Dashboards específicos para Estudiantes, Profesores, Administrativos y Superadministradores.

## Configuración del Entorno de Desarrollo

Sigue estos pasos para poner el proyecto en marcha en tu máquina local.

### 1. Requisitos Previos

*   Python 3.8+
*   MySQL Server
*   `pip` (Administrador de paquetes de Python)
*   `venv` (Módulo para entornos virtuales de Python)

### 2. Clonar el Repositorio (Si aplica)

Si el proyecto no está en tu máquina, clónalo:

```bash
git clone <url-del-repositorio>
cd dojo_project
```

### 3. Crear y Activar el Entorno Virtual

Es fundamental usar un entorno virtual para aislar las dependencias del proyecto:

```bash
python -m venv venv
source venv/bin/activate  # En Linux/macOS
# venv\Scripts\activate  # En Windows
```

### 4. Instalar Dependencias

Todas las dependencias están listadas en `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 5. Configuración de la Base de Datos MySQL

Este proyecto utiliza MySQL. Necesitas crear una base de datos y un usuario para el proyecto.

**Abre tu terminal MySQL (como `root` o con un usuario con permisos suficientes):**

```bash
sudo mysql -u root -p
```

**Dentro de la consola MySQL, ejecuta los siguientes comandos:**

```sql
CREATE DATABASE dojo_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'dojo_user'@'localhost' IDENTIFIED BY 'dojo_pass'; -- Cambia 'dojo_pass' por una contraseña segura
GRANT ALL PRIVILEGES ON dojo_db.* TO 'dojo_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

**Importante:**
*   Cambia `dojo_pass` por una contraseña robusta para tu usuario de base de datos.
*   Para ejecutar las pruebas, tu usuario `dojo_user` también necesita permisos sobre la base de datos `test_dojo_db`. Si encuentras errores al ejecutar pruebas, asegúrate de que tiene los permisos necesarios (por ejemplo, `GRANT ALL PRIVILEGES ON test_dojo_db.* TO 'dojo_user'@'localhost';`).

### 6. Configurar Variables de Entorno (`.env`)

Para proteger información sensible, el proyecto utiliza variables de entorno.

Crea un archivo `.env` en la raíz del proyecto (`/home/oscar-torres/dojo_project/.env`) con el siguiente contenido. **Asegúrate de reemplazar los valores de ejemplo con tus propios secretos y configuraciones:**

```
# .env
DJANGO_SECRET_KEY='tu_clave_secreta_aqui_para_produccion' # Genera una clave segura
DEBUG=True # Cambia a False para producción
ALLOWED_HOSTS='localhost,127.0.0.1' # Añade tus dominios de producción separados por coma

# Configuración de la Base de Datos
DB_NAME='dojo_db'
DB_USER='dojo_user'
DB_PASSWORD='dojo_pass' # La contraseña que estableciste en MySQL
DB_HOST='localhost'
DB_PORT='3306'
```

**Nota:** Para cargar estas variables, necesitarás instalar `python-dotenv` y añadir `load_dotenv()` en tu `settings.py` o asegurarte de que tu entorno de despliegue las carga automáticamente. Por simplicidad en desarrollo, puedes añadirlas directamente al entorno antes de ejecutar el servidor, o usar una biblioteca como `django-environ`.

### 7. Aplicar Migraciones de la Base de Datos

```bash
python manage.py makemigrations
python manage.py migrate
```

### 8. Crear un Superusuario (Administrador)

Necesitarás un usuario administrador para acceder al panel de Django y a las vistas de Superadmin:

```bash
python manage.py createsuperuser
```

Sigue las instrucciones en pantalla para crear tu superusuario.

### 9. Ejecutar el Servidor de Desarrollo

```bash
python manage.py runserver
```

El servidor estará disponible en `http://127.0.0.1:8000/`.

## Despliegue en Producción

Para desplegar en producción, asegúrate de:

1.  **`DEBUG = False`** en tu `settings.py` (controlado por la variable de entorno `DEBUG`).
2.  **`ALLOWED_HOSTS`** contenga los dominios de tu sitio web de producción (controlado por la variable de entorno `ALLOWED_HOSTS`).
3.  **`DJANGO_SECRET_KEY`** esté definida con una clave secreta muy segura y única en tu entorno de producción.
4.  **Servir archivos estáticos:** Configura tu servidor web (Nginx, Apache) para servir los archivos estáticos de Django. Primero, recolecta los archivos estáticos:
    ```bash
    python manage.py collectstatic
    ```
5.  **Configurar un Servidor WSGI:** Utiliza un servidor WSGI como Gunicorn o uWSGI para servir tu aplicación Django en producción.
6.  **Base de Datos Segura:** Asegúrate de que tu base de datos MySQL esté configurada de forma segura y accesible desde tu servidor de aplicación.
7.  **HTTPS:** Configura HTTPS para todo el tráfico de tu sitio.

## Ejecución de Pruebas

Para ejecutar la suite de pruebas del proyecto:

```bash
python manage.py test
```

**Nota sobre pruebas:** Si encuentras errores de permisos al ejecutar las pruebas, como `Access denied for user 'dojo_user'@'localhost' to database 'test_dojo_db'`, asegúrate de que tu usuario de base de datos (`dojo_user` en este ejemplo) tenga permisos para crear bases de datos de prueba. Puedes conceder este permiso manualmente en tu consola MySQL:

```sql
GRANT ALL PRIVILEGES ON test_dojo_db.* TO 'dojo_user'@'localhost';
FLUSH PRIVILEGES;
```

