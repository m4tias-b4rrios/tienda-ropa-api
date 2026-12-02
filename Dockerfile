# Imagen base: Linux liviano con Python 3.14 instalado
FROM python:3.14-slim

# No crear archivos .pyc y mostrar los mensajes en los logs al instante
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Carpeta de trabajo dentro del contenedor
WORKDIR /app

# Primero se copian e instalan las dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Luego se copia el resto del proyecto
COPY . .

# Al arrancar: aplica las migraciones y luego inicia Gunicorn
# en el puerto que entrega Render (variable PORT; 10000 si no existe)
CMD ["sh", "-c", "python manage.py migrate && gunicorn tienda_project.wsgi:application --bind 0.0.0.0:${PORT:-10000}"]