# AHORCADO GAME
## Proyecto 2: Arquitectura de Computadoras

**Universidad:** UTH  
**Asignatura:** Arquitectura de Computadoras  
**Catedrático:** Ing. Ricardo Lagos  
**Grupo:** 2

---

## 1. Integrantes del grupo

| N.º | Nombre completo | Número de cuenta |
|---:|---|---|
| 1 | Jeancarlo Murillo Ortiz | 202210060019 |
| 2 | Olman Darío Peña Espinal | 202510010127 |
| 3 | Brayan Adonay Cedillo Mayorga | 202310010645 |
| 4 | Edwin Daniel Díaz Orellana | 202130030079 |
| 5 | Carlos Josué López | 202430060683 |
| 6 | David Alonso Padilla Brizuela | 202430010027 |
| 7 | Alexis Joel Márquez Vásquez | 202230060291 |

---

## 2. Descripción del proyecto

AHORCADO GAME es una aplicación web desarrollada con Django y Python. Su objetivo es ofrecer una versión interactiva del clásico juego del ahorcado, incorporando diferentes niveles de dificultad, registro de usuarios, autenticación, historial de partidas y estadísticas.

El sistema utiliza PostgreSQL para almacenar la información y Docker para ejecutar los servicios de forma aislada y organizada.

## 3. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python 3.12 | Lenguaje de programación |
| Django 5.2 | Framework web |
| PostgreSQL 16 | Sistema de gestión de base de datos |
| Docker | Contenerización |
| Docker Compose | Administración de servicios |
| Gunicorn 23 | Servidor WSGI |
| Caddy 2 | Proxy inverso y servidor de archivos estáticos |
| HTML, CSS y JavaScript | Interfaz del videojuego |

## 4. Arquitectura del sistema

El proyecto utiliza una arquitectura de tres servicios principales:

- **Caddy:** recibe las solicitudes HTTP y las dirige hacia Django. También sirve los archivos estáticos y multimedia.
- **Web:** ejecuta la aplicación Django mediante Gunicorn.
- **DB:** almacena los usuarios, perfiles, palabras, partidas y movimientos mediante PostgreSQL.

### Redes

Se utilizan dos redes:

- `frontend`: permite la comunicación entre Caddy y la aplicación web.
- `backend`: red interna para la comunicación entre Django y PostgreSQL.

La base de datos no publica puertos al exterior.

### Volúmenes

- `postgres_data`: conserva los datos de PostgreSQL.
- `staticfiles`: conserva los archivos estáticos recopilados.
- `mediafiles`: conserva los archivos multimedia.
- `caddy_data` y `caddy_config`: conservan la configuración y datos de Caddy.

## 5. Funcionalidades principales

- Registro de usuarios e inicio de sesión.
- Perfiles de jugadores.
- Diferentes niveles de dificultad.
- Desarrollo y finalización de partidas.
- Sistema de puntuación.
- Historial de partidas.
- Estadísticas y clasificación.
- Música y efectos de sonido.
- Preferencias de audio.
- Persistencia de la información mediante PostgreSQL.

## 6. Requisitos para ejecutar el proyecto

Se necesita:

- Windows, Linux o macOS.
- Docker Desktop o Docker Engine.
- Docker Compose.
- Git.
- Navegador web actualizado.

## 7. Instalación y ejecución local

### 7.1 Clonar el repositorio

```bash
git clone URL_DEL_REPOSITORIO
cd Proyecto_Ahorcado
```

### 7.2 Configurar variables de entorno

Crear el archivo `.env` a partir del archivo de ejemplo:

```bash
cp .env.example .env
```

En Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Editar `.env` y configurar las credenciales de PostgreSQL, la clave secreta de Django y las variables necesarias para el entorno local.

El archivo `.env` contiene información privada y no debe subirse al repositorio.

### 7.3 Construir y ejecutar los servicios

```bash
docker compose build web
docker compose up -d
```

Comprobar el estado:

```bash
docker compose ps
```

### 7.4 Acceder a la aplicación

Abrir en el navegador:

```text
http://localhost/
```

La dirección definitiva dependerá de la configuración del entorno.

## 8. Administración de los contenedores

### Consultar servicios

```bash
docker compose ps
```

### Consultar registros

```bash
docker compose logs -f web
docker compose logs -f caddy
docker compose logs -f db
```

### Reiniciar servicios

```bash
docker compose restart
```

### Detener servicios

```bash
docker compose stop
```

### Iniciar servicios

```bash
docker compose start
```

### Consultar procesos

```bash
docker compose top web
```

### Consultar consumo de recursos

```bash
docker stats --no-stream
```

### Consultar redes y volúmenes

```bash
docker network ls
docker volume ls
```

## 9. Migraciones y archivos estáticos

Ejecutar migraciones:

```bash
docker compose exec web python manage.py migrate
```

Recopilar archivos estáticos:

```bash
docker compose exec web python manage.py collectstatic --noinput
```

Ejecutar pruebas automatizadas:

```bash
docker compose exec web python manage.py test
```

## 10. Despliegue en servidor Linux

El despliegue público del proyecto contempla un servidor Linux con Docker Engine y Docker Compose.

Los pasos previstos son:

1. Preparar una máquina virtual Linux.
2. Crear un usuario administrativo sin utilizar root para las operaciones habituales.
3. Configurar acceso SSH mediante llave.
4. Instalar Docker Engine desde su repositorio oficial.
5. Configurar el firewall para permitir los puertos 22, 80 y 443.
6. Clonar el repositorio.
7. Crear el archivo `.env` con credenciales seguras.
8. Configurar el dominio y los registros DNS.
9. Configurar Caddy como proxy inverso.
10. Activar HTTPS y certificados.
11. Configurar `DEBUG=False`, `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`.
12. Ejecutar las comprobaciones de seguridad de Django.

Comprobación de despliegue:

```bash
docker compose exec web python manage.py check --deploy
```

**Estado:** esta etapa queda pendiente hasta disponer del servidor Linux y dominio público.

## 11. Actualización conservando los datos

Para actualizar la aplicación:

```bash
git pull
docker compose build web
docker compose up -d web
docker compose exec web python manage.py migrate
```

Después se debe comprobar que los usuarios, partidas e historial continúan disponibles.

## 12. Respaldos y recuperación de PostgreSQL

### Crear un respaldo

```bash
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > respaldo_ahorcado.dump
```

El respaldo debe almacenarse también fuera del servidor.

### Restaurar un respaldo

La restauración sobre una base existente requiere verificar primero el archivo y seleccionar el respaldo correcto.

```bash
docker compose exec -T db pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists < respaldo_ahorcado.dump
```

**Importante:** este procedimiento reemplaza objetos existentes de la base de datos. Debe ejecutarse únicamente después de verificar el respaldo y tener una copia de seguridad adicional.

## 13. Persistencia de datos

Para comprobar que los datos sobreviven a la recreación de los contenedores:

```bash
docker compose down
docker compose up -d
```

No utilizar `docker compose down -v`, ya que puede eliminar los volúmenes y los datos persistentes.

Después del reinicio, comprobar el acceso de los usuarios y el historial de partidas.

## 14. Pruebas automatizadas

El proyecto utiliza el framework de pruebas de Django.

Ejecutar:

```bash
docker compose exec web python manage.py test
```

Las pruebas deben verificar el funcionamiento de la lógica del juego, el cálculo de puntuación, la finalización de partidas, las acciones posteriores al final, la duplicación de jugadas y la privacidad entre usuarios.

## 15. Seguridad y configuración

- El archivo `.env` no se publica en GitHub.
- Las credenciales deben mantenerse fuera del código fuente.
- PostgreSQL no debe tener puertos publicados en el servidor público.
- Django debe ejecutarse con Gunicorn y no con `runserver` en producción.
- El entorno público debe utilizar `DEBUG=False`.
- Caddy debe gestionar el acceso HTTPS.
- Los respaldos deben conservarse fuera del servidor.

## 16. Usuario de prueba

**URL local:** http://localhost/

**Usuario de evaluación:** pendiente de definir por el grupo.

Las credenciales de evaluación deberán incorporarse cuando se prepare el entorno definitivo, evitando publicar contraseñas privadas en el repositorio.

---

## 17. Referencias técnicas

- Django: https://docs.djangoproject.com/
- Gunicorn: https://gunicorn.org/
- Docker Compose: https://docs.docker.com/compose/
- Docker Engine: https://docs.docker.com/engine/
- Caddy: https://caddyserver.com/docs/
- PostgreSQL: https://www.postgresql.org/docs/16/
- Kenney: https://kenney.nl/assets
- Freesound: https://freesound.org/
- Pixabay: https://pixabay.com/music/
- OpenGameArt: https://opengameart.org/

---

**AHORCADO GAME**  
**Proyecto 2: Arquitectura de Computadoras**  
**Grupo 2 - UTH**