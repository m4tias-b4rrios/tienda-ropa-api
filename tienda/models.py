from django.db import models


# Categoria: agrupa los productos (Poleras, Pantalones, Chaquetas)
class Categoria(models.Model):
    nombre = models.CharField(max_length=50)

    # Texto con que se muestra una categoria (por ejemplo, en la shell o el admin)
    def __str__(self):
        return self.nombre


# Producto: cada prenda de la tienda; pertenece a una categoria
class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    talla = models.CharField(max_length=5)
    color = models.CharField(max_length=30)
    precio = models.PositiveIntegerField()
    stock = models.PositiveIntegerField(default=0)
    # Relacion 1:N: muchas prendas pertenecen a una categoria.
    # CASCADE: si se borra la categoria, se borran sus productos.
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)

    def __str__(self):
        return self.nombre


# Venta: registra la venta de un producto a un cliente
class Venta(models.Model):
    # Relacion 1:N: un producto puede tener muchas ventas.
    # CASCADE: si se borra el producto, se borran sus ventas.
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cliente = models.CharField(max_length=100)
    cantidad = models.PositiveIntegerField(default=1)
    # Django guarda la fecha y hora actual al crear la venta
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.cliente