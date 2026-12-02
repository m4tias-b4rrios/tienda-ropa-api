from django.urls import path
from . import views

urlpatterns = [
    # Rutas web (paginas HTML)
    path('', views.inicio, name='inicio'),
    path('productos/', views.lista_productos, name='productos'),
    path('ventas/', views.lista_ventas, name='ventas'),

    # Rutas API REST (respuestas JSON)
    path('api/categorias/', views.api_listar_categorias, name='api_listar_categorias'),
    path('api/productos/', views.api_listar_productos, name='api_listar_productos'),
    path('api/productos/crear/', views.api_crear_producto, name='api_crear_producto'),
    path('api/productos/<int:id_producto>/', views.api_detalle_producto, name='api_detalle_producto'),
    path('api/productos/<int:id_producto>/editar/', views.api_editar_producto, name='api_editar_producto'),
    path('api/productos/<int:id_producto>/eliminar/', views.api_eliminar_producto, name='api_eliminar_producto'),
]