# Bitácora de uso de IA — Evaluación Final

**Proyecto:** Tienda de Ropa (API REST Django + React)
**Alumno:** Matías Barrios
**Asignatura:** Programación Back End (TI3041) — INACAP Santiago Sur
**Herramienta de IA usada:** Claude (Anthropic)

## Links del proyecto

| Qué | Link |
| --- | --- |
| Repositorio de la API (backend) | https://github.com/m4tias-b4rrios/tienda-ropa-api |
| Repositorio del frontend (React) | https://github.com/m4tias-b4rrios/tienda-ropa-frontend |
| API publicada en Render | https://tienda-ropa-api-demf.onrender.com/api/productos/ |
| Frontend publicado en Vercel | https://tienda-ropa-frontend-ten.vercel.app |

## Cómo trabajé

Partí de mi proyecto de la Evaluación 2 (modelos, vistas, templates y datos iniciales) y lo llevé a producción. Usé la IA como apoyo para planificar, resolver dudas y revisar mi trabajo, pero el desarrollo, las pruebas y el despliegue los hice yo:

- Preparé el entorno, instalé los paquetes y generé `requirements.txt`.
- Integré en mi proyecto las vistas de la API, las validaciones, la configuración con variables de entorno, el `Dockerfile` y el frontend React.
- Probé cada endpoint en Postman (200, 201, 400, 404 y 405) y el CRUD completo en el navegador.
- Creé los repositorios en GitHub, la base PostgreSQL y el servicio en Render, configuré las variables de entorno y cargué los datos iniciales.
- Publiqué el frontend en Vercel y comprobé que funcionara con la API en Render.
- Decidí el alcance: cumplir la pauta base más el bonus de Vercel, sin JWT.

Cuando algo fallaba, leí el error, busqué la causa y lo corregí. Cuando una explicación de la IA no me calzaba, le pedí que la justificara.

## 1. Prompts principales

1. Le pedí ordenar el trabajo en fases según la pauta: API REST, PostgreSQL en Render, Dockerfile con Gunicorn, variables de entorno y frontend React con CRUD.
2. Le pedí revisar mi proyecto de la Evaluación 2 contra los criterios de la rúbrica para identificar qué faltaba.
3. Le pedí ejemplos de código completos para cada archivo, indicando qué partes eran nuevas, para integrarlos en mi proyecto entendiendo cada cambio.
4. Le pedí limitarse a lo que exige la pauta, sin agregar herramientas ni pasos opcionales.
5. Le consulté conceptos que no dominaba: la `SECRET_KEY`, las sesiones y los tokens CSRF, Docker, CORS y los hooks de React.

## 2. Errores y alucinaciones detectadas

### Errores de la IA

| Qué dijo la IA | Qué era lo correcto | Cómo lo detecté |
| --- | --- | --- |
| "La `SECRET_KEY` firma las sesiones y los tokens CSRF" | La `SECRET_KEY` firma las sesiones y los enlaces para restablecer contraseñas. El token CSRF es un valor aleatorio y no la usa | Pedí una explicación más profunda de sesiones y CSRF; al revisarla, la afirmación no se sostenía y se corrigió |
| "`runserver` atiende de a una petición y Gunicorn varias a la vez" | `runserver` también puede atender varias. La diferencia real es que Django advierte que `runserver` no se use en producción; Gunicorn está hecho para producción | Pedí revisar cada afirmación de la guía de estudio y apareció este error |
| Indicó un número de línea aproximado en `ProductoFormulario.jsx` | El número exacto era otro | Pedí los números de línea exactos y los comparé con mi archivo |

Estos errores me mostraron que la IA puede explicar con seguridad algo que no es exacto, así que verifiqué las explicaciones antes de usarlas en la defensa.

## 3. Refactorización

| Qué había en la Evaluación 2 | Qué sugirió la IA | Qué hice yo |
| --- | --- | --- |
| `fecha = models.DateTimeField(auto_now_add='TRUE')` | `'TRUE'` con comillas es texto, no el booleano `True` | Lo cambié a `auto_now_add=True` y ejecuté `makemigrations` y `migrate` |
| Los `except` respondían 400 aunque el producto no existiera | Separar `Producto.DoesNotExist` (404) de `Exception` (500), en ese orden | Lo apliqué en detalle, editar y eliminar, y lo probé en Postman |
| Crear y editar no validaban los datos | Validar campos obligatorios, que precio y stock sean enteros ≥ 0 y que la categoría exista, respondiendo 400 | Agregué las validaciones y probé cada caso en Postman |
| No había ruta para un producto por id ni para listar categorías | Agregar `api_detalle_producto` y `api_listar_categorias` | Agregué las vistas y sus rutas en `urls.py` |
| La respuesta de un producto solo traía el id de la categoría | Crear `producto_a_diccionario` con `categoria_nombre` | El listado y el detalle responden igual, y React muestra "Poleras" en vez de `1` |
| `SECRET_KEY`, `DEBUG` y la base de datos escritos en `settings.py` | Leerlos desde variables de entorno con `os.environ.get` y `dj_database_url` | El mismo `settings.py` funciona en mi Mac (SQLite) y en Render (PostgreSQL) sin subir secretos a GitHub |

## 4. Justificación técnica

| Decisión | Por qué |
| --- | --- |
| PostgreSQL en vez de SQLite en producción | En Render el contenedor se recrea en cada despliegue y `db.sqlite3` se perdería. PostgreSQL es un servicio aparte que conserva los datos. La pauta prohíbe SQLite en el despliegue |
| Gunicorn en vez de `runserver` | `runserver` es solo para desarrollar; Django advierte que no se use en producción. Gunicorn es un servidor WSGI pensado para producción |
| Docker | Empaqueta Python, los paquetes y el código para que la API funcione igual en cualquier servidor. Render construye la imagen leyendo el `Dockerfile` |
| `migrate` en el `CMD` del Dockerfile | El plan gratis de Render no tiene consola, así que las migraciones se ejecutan cada vez que el contenedor arranca |
| Variables de entorno | Para no subir la `SECRET_KEY` ni la contraseña de la base a GitHub, y usar el mismo código en mi Mac y en Render |
| `DEBUG=False` en Render | Con `True`, los errores muestran código y configuración a cualquiera |
| `django-cors-headers` | El navegador bloquea que React (otro dominio) lea las respuestas de la API. CORS es la autorización que da el servidor |
| Validar en React y en Django | React avisa al usuario al instante; Django protege los datos, porque la API también se puede usar sin React, como en Postman |
| React con Vite y Bootstrap por CDN | Vite crea y ejecuta el proyecto; Bootstrap da estilos a la tabla, alertas y spinner sin escribir CSS |
| Frontend en Vercel (bonus) | Deja la arquitectura completa en la nube con HTTPS. Vercel construye el proyecto con `npm run build` y usa la variable `VITE_API_URL` |
| Sin JWT | Decidí enfocarme en cumplir completa la pauta base y el bonus de Vercel, en vez de agregar autenticación que no era obligatoria |

**Flujo de datos:** React (Vercel) envía la petición con `fetch` a la API (Render) → `urls.py` elige la vista → `views.py` valida los datos y usa el modelo → Django guarda o lee en PostgreSQL → la API responde en JSON con su código HTTP → React actualiza la tabla y muestra la alerta.

## Conclusión

Desarrollé y desplegué el proyecto con la IA como herramienta de apoyo, no como reemplazo. Me ayudó a avanzar más rápido y a resolver dudas, pero la usé de forma crítica: detecté afirmaciones incorrectas en sus explicaciones, resolví los errores que aparecieron, probé todo en Postman y en el navegador, y tomé las decisiones técnicas del proyecto.
