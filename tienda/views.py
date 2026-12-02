import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Categoria, Producto, Venta


# ---------- VISTAS WEB (devuelven HTML) ----------

# Pagina de inicio: muestra un titulo y la cantidad de registros de cada tabla
def inicio(request):
    contexto = {
        'titulo': 'Bienvenido a la tienda de ropa',
        'mensaje': 'Catalogo de productos y registro de ventas',
        'total_categorias': Categoria.objects.count(),
        'total_productos': Producto.objects.count(),
        'total_ventas': Venta.objects.count(),
    }
    return render(request, 'inicio.html', contexto)


# Pagina de productos: trae todos los productos y los muestra en una tabla
def lista_productos(request):
    productos = Producto.objects.all()
    contexto = {
        'productos': productos,
    }
    return render(request, 'productos.html', contexto)


# Pagina de ventas: trae todas las ventas y las muestra en una tabla
def lista_ventas(request):
    ventas = Venta.objects.all()
    contexto = {
        'ventas': ventas,
    }
    return render(request, 'ventas.html', contexto)


# ---------- API REST (devuelve JSON) ----------

# Funcion de apoyo: convierte un producto en un diccionario para enviarlo como JSON.
# Incluye el nombre de la categoria para que React pueda mostrarlo.
def producto_a_diccionario(producto):
    return {
        'id': producto.id,
        'nombre': producto.nombre,
        'talla': producto.talla,
        'color': producto.color,
        'precio': producto.precio,
        'stock': producto.stock,
        'categoria': producto.categoria.id,
        'categoria_nombre': producto.categoria.nombre,
    }


# GET: devuelve la lista de categorias (React la usa para el selector del formulario)
def api_listar_categorias(request):
    if request.method == 'GET':
        categorias = Categoria.objects.all().order_by('id').values('id', 'nombre')
        return JsonResponse(list(categorias), safe=False)
    return JsonResponse({'error': 'Metodo no permitido'}, status=405)


# GET: devuelve la lista de todos los productos
def api_listar_productos(request):
    if request.method == 'GET':
        productos = Producto.objects.all().order_by('id')
        lista_productos = []
        for producto in productos:
            lista_productos.append(producto_a_diccionario(producto))
        return JsonResponse(lista_productos, safe=False)
    return JsonResponse({'error': 'Metodo no permitido'}, status=405)


# GET: devuelve un solo producto, buscado por su id
def api_detalle_producto(request, id_producto):
    if request.method == 'GET':
        try:
            producto = Producto.objects.get(id=id_producto)
            return JsonResponse(producto_a_diccionario(producto))
        except Producto.DoesNotExist:
            # El producto con ese id no existe en la base de datos
            return JsonResponse({'error': 'producto no encontrado'}, status=404)
        except Exception as e:
            # Error inesperado del servidor
            return JsonResponse({'error': 'Error interno del servidor', 'detalle': str(e)}, status=500)
    return JsonResponse({'error': 'Metodo no permitido'}, status=405)


# POST: crea un producto nuevo con los datos enviados en JSON.
# Antes de crear, valida los datos; si algo esta mal responde 400.
@csrf_exempt
def api_crear_producto(request):
    if request.method == 'POST':

        # 1. Convertir el body en diccionario; si no es JSON valido, responde 400
        try:
            body = json.loads(request.body.decode('utf-8'))
        except json.JSONDecodeError:
            return JsonResponse({'error': 'El body debe ser un JSON valido'}, status=400)

        # 2. Revisar que vengan todos los campos obligatorios y que no esten vacios
        campos_obligatorios = ['nombre', 'talla', 'color', 'precio', 'categoria']
        faltantes = []
        for campo in campos_obligatorios:
            if campo not in body or body[campo] == '':
                faltantes.append(campo)
        if faltantes:
            return JsonResponse({'error': 'Faltan campos obligatorios', 'campos': faltantes}, status=400)

        # 3. El precio debe ser un numero entero y no negativo
        precio = body['precio']
        if not isinstance(precio, int) or precio < 0:
            return JsonResponse({'error': 'El precio debe ser un numero entero mayor o igual a 0'}, status=400)

        # 4. El stock es opcional (vale 0 si no viene), pero si viene debe ser entero y no negativo
        stock = body.get('stock', 0)
        if not isinstance(stock, int) or stock < 0:
            return JsonResponse({'error': 'El stock debe ser un numero entero mayor o igual a 0'}, status=400)

        # 5. La categoria enviada tiene que existir
        try:
            categoria = Categoria.objects.get(id=body['categoria'])
        except Categoria.DoesNotExist:
            return JsonResponse({'error': 'La categoria indicada no existe'}, status=400)

        # 6. Con los datos validados, crear el producto en la base de datos
        try:
            nuevo_producto = Producto.objects.create(
                nombre=body['nombre'],
                talla=body['talla'],
                color=body['color'],
                precio=precio,
                stock=stock,
                categoria=categoria,
            )
            return JsonResponse({'mensaje': 'Producto creado', 'id': nuevo_producto.id}, status=201)
        except Exception as e:
            # Error inesperado del servidor (no causado por los datos enviados)
            return JsonResponse({'error': 'Error interno del servidor', 'detalle': str(e)}, status=500)

    return JsonResponse({'error': 'Metodo no permitido'}, status=405)


# PUT / PATCH: modifica un producto existente; solo cambia los campos enviados.
# Cada campo que viene se valida; si algo esta mal responde 400.
@csrf_exempt
def api_editar_producto(request, id_producto):
    if request.method == 'PUT' or request.method == 'PATCH':

        # 1. Buscar el producto; si no existe, responde 404
        try:
            producto = Producto.objects.get(id=id_producto)
        except Producto.DoesNotExist:
            return JsonResponse({'error': 'producto no encontrado'}, status=404)

        # 2. Convertir el body en diccionario; si no es JSON valido, responde 400
        try:
            body = json.loads(request.body.decode('utf-8'))
        except json.JSONDecodeError:
            return JsonResponse({'error': 'El body debe ser un JSON valido'}, status=400)

        # 3. Los campos de texto, si vienen, no pueden estar vacios
        for campo in ['nombre', 'talla', 'color']:
            if campo in body and body[campo] == '':
                return JsonResponse({'error': 'El campo ' + campo + ' no puede estar vacio'}, status=400)

        # 4. El precio, si viene, debe ser un numero entero y no negativo
        if 'precio' in body:
            if not isinstance(body['precio'], int) or body['precio'] < 0:
                return JsonResponse({'error': 'El precio debe ser un numero entero mayor o igual a 0'}, status=400)

        # 5. El stock, si viene, debe ser un numero entero y no negativo
        if 'stock' in body:
            if not isinstance(body['stock'], int) or body['stock'] < 0:
                return JsonResponse({'error': 'El stock debe ser un numero entero mayor o igual a 0'}, status=400)

        # 6. La categoria, si viene, tiene que existir
        if 'categoria' in body:
            try:
                producto.categoria = Categoria.objects.get(id=body['categoria'])
            except Categoria.DoesNotExist:
                return JsonResponse({'error': 'La categoria indicada no existe'}, status=400)

        # 7. Cambiar solo los campos que vinieron; los demas quedan como estaban
        producto.nombre = body.get('nombre', producto.nombre)
        producto.talla = body.get('talla', producto.talla)
        producto.color = body.get('color', producto.color)
        producto.precio = body.get('precio', producto.precio)
        producto.stock = body.get('stock', producto.stock)

        # 8. Guardar los cambios en la base de datos
        try:
            producto.save()
            return JsonResponse({'mensaje': 'Producto actualizado'})
        except Exception as e:
            # Error inesperado del servidor (no causado por los datos enviados)
            return JsonResponse({'error': 'Error interno del servidor', 'detalle': str(e)}, status=500)

    return JsonResponse({'error': 'Metodo no permitido'}, status=405)


# DELETE: borra un producto (y sus ventas, por el CASCADE)
@csrf_exempt
def api_eliminar_producto(request, id_producto):
    if request.method == 'DELETE':
        try:
            producto = Producto.objects.get(id=id_producto)
            producto.delete()
            return JsonResponse({'mensaje': 'Producto eliminado'})
        except Producto.DoesNotExist:
            # El producto con ese id no existe en la base de datos
            return JsonResponse({'error': 'producto no encontrado'}, status=404)
        except Exception as e:
            # Error inesperado del servidor
            return JsonResponse({'error': 'Error interno del servidor', 'detalle': str(e)}, status=500)
    return JsonResponse({'error': 'Metodo no permitido'}, status=405)