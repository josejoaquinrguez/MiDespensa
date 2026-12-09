import customtkinter as ctk
import sys
import os
from tkinter import messagebox

ruta_principal = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.append(ruta_principal)

import main

# Configuración de apariencia
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

# Ventana principal
app = ctk.CTk()
app.title("Mi Despensa")
app.geometry("1100x700")
app.minsize(900, 600)

# Distribución principal
app.grid_columnconfigure(1, weight=1)
app.grid_rowconfigure(0, weight=1)

# Menú lateral
menu = ctk.CTkFrame(app, width=220, corner_radius=0)
menu.grid(row=0, column=0, sticky="nsew")
menu.grid_propagate(False)

# Zona de contenido
contenido = ctk.CTkFrame(app, corner_radius=0)
contenido.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
contenido.grid_columnconfigure(0, weight=1)


# Función para cambiar de sección

def mostrar_seccion(seccion):

    # Limpiar el contenido anterior
    for elemento in contenido.winfo_children():
        elemento.destroy()

    # APARTADO INICIO
    if seccion == "Inicio":

        despensa = main.cargar_despensa()

        titulo_seccion = ctk.CTkLabel(
            contenido,
            text="Resumen de tu despensa",
            font=("Arial", 28, "bold")
        )
        titulo_seccion.pack(pady=(40, 20))

        tarjeta = ctk.CTkFrame(contenido)
        tarjeta.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(
            tarjeta,
            text="Productos diferentes",
            font=("Arial", 18)
        ).pack(pady=(15, 5))

        ctk.CTkLabel(
            tarjeta,
            text=str(len(despensa)),
            font=("Arial", 32, "bold")
        ).pack(pady=(0, 15))

        ctk.CTkLabel(
            contenido,
            text="Inventario actual",
            font=("Arial", 22, "bold")
        ).pack(pady=(25, 10))

        for nombre, cantidad in despensa.items():

            fila = ctk.CTkFrame(contenido)
            fila.pack(fill="x", padx=30, pady=4)

            ctk.CTkLabel(
                fila,
                text=nombre,
                font=("Arial", 16)
            ).pack(side="left", padx=20, pady=10)

            ctk.CTkLabel(
                fila,
                text=f"Cantidad: {cantidad}",
                font=("Arial", 16)
            ).pack(side="right", padx=20, pady=10)

# APARTADO AÑADIR PRODUCTO
    elif seccion == "Añadir producto":

        titulo = ctk.CTkLabel(
            contenido,
            text="Añadir producto",
            font=("Arial", 28, "bold")
        )
        titulo.pack(pady=(40, 30))

        formulario = ctk.CTkFrame(contenido)
        formulario.pack(padx=40, pady=10, fill="x")

        # Nombre
        ctk.CTkLabel(
            formulario,
            text="Nombre del producto"
        ).pack(anchor="w", padx=20, pady=(20, 5))

        entrada_nombre = ctk.CTkEntry(
            formulario,
            placeholder_text="Ej. Leche"
        )
        entrada_nombre.pack(fill="x", padx=20, pady=5)

        # Cantidad
        ctk.CTkLabel(
            formulario,
            text="Cantidad"
        ).pack(anchor="w", padx=20, pady=(15, 5))

        entrada_cantidad = ctk.CTkEntry(
            formulario,
            placeholder_text="Ej. 3"
        )
        entrada_cantidad.pack(fill="x", padx=20, pady=5)

        # Categoría
        ctk.CTkLabel(
            formulario,
            text="Categoría"
        ).pack(anchor="w", padx=20, pady=(15, 5))

        categorias_disponibles = main.cargar_categorias()["disponibles"]

        selector_categoria = ctk.CTkOptionMenu(
            formulario,
            values=["Seleccionar categoría"] + categorias_disponibles
)
        selector_categoria.pack(anchor="w", padx=20, pady=5)

        # Mensaje de información
        mensaje = ctk.CTkLabel(
            formulario,
            text=""
        )
        mensaje.pack(pady=10)

        # Función para guardar el producto
        def guardar_producto():

            producto = entrada_nombre.get().strip()
            cantidad_texto = entrada_cantidad.get().strip()

            if not producto:
                mensaje.configure(
                    text="Debes escribir un producto.",
                    text_color="red"
                )
                return

            try:
                cantidad = int(cantidad_texto)
            except ValueError:
                mensaje.configure(
                    text="Introduce una cantidad válida.",
                    text_color="red"
                )
                return

            if cantidad <= 0:
                mensaje.configure(
                    text="La cantidad debe ser mayor que cero.",
                    text_color="red"
                )
                return

            despensa = main.cargar_despensa()
            categorias = main.cargar_categorias()

            # Buscar si el producto ya existe
            existente = main.buscar_producto(despensa, producto)

            if existente:
                producto = existente

            # Comprobar si ya tiene categoría
            productos_categorias = categorias["productos"]

            categoria_existente = main.buscar_producto(
            productos_categorias, producto
)

            categoria_seleccionada = selector_categoria.get()

            if categoria_seleccionada != "Seleccionar categoría":
                categoria = categoria_seleccionada

            elif categoria_existente:
                categoria = productos_categorias[categoria_existente]

            else:
                categoria = main.detectar_categoria(producto)

            if not categoria:
                mensaje.configure(
                    text="Selecciona una categoría.",
                    text_color="red"
                )
                return

            # Actualizar inventario
            if producto in despensa:
                despensa[producto] += cantidad
            else:
                despensa[producto] = cantidad

            # Guardar datos
            categorias["productos"][producto] = categoria

            main.guardar_despensa(despensa)
            main.guardar_categorias(categorias)

            mensaje.configure(
                text=f"{producto} añadido correctamente.",
                text_color="green"
            )

            entrada_nombre.delete(0, "end")
            entrada_cantidad.delete(0, "end")
            selector_categoria.set("Seleccionar categoría")

        # Botón guardar
        boton_guardar = ctk.CTkButton(
            formulario,
            text="Añadir producto",
            height=40,
            command=guardar_producto
        )
        boton_guardar.pack(pady=(10, 25))



    # APARTADO CATEGORÍAS
    elif seccion == "Categorías":

        despensa = main.cargar_despensa()
        datos_categorias = main.cargar_categorias()
        
        # Crear zona desplazable
        zona_categorias = ctk.CTkScrollableFrame(contenido)
        zona_categorias.pack(fill="both", expand=True, padx=10, pady=10)

        productos = datos_categorias["productos"]
        categorias_disponibles = datos_categorias["disponibles"]

        titulo = ctk.CTkLabel(
            zona_categorias,
            text="Gestionar categorías",
            font=("Arial", 28, "bold")
        )
        titulo.pack(pady=(30, 20))

        # TARJETAS DE RESUMEN
        marco_tarjetas = ctk.CTkFrame(zona_categorias)
        marco_tarjetas.pack(fill="x", padx=25, pady=10)

        for categoria in categorias_disponibles:

            cantidad = sum(
                1 for producto in despensa
                if productos.get(producto) == categoria
            )

            tarjeta = ctk.CTkFrame(marco_tarjetas)
            tarjeta.pack(
                side="left",
                expand=True,
                fill="both",
                padx=5,
                pady=5
            )

            ctk.CTkLabel(
                tarjeta,
                text=categoria,
                font=("Arial", 16, "bold")
            ).pack(pady=(12, 5))

            ctk.CTkLabel(
                tarjeta,
                text=str(cantidad),
                font=("Arial", 26, "bold")
            ).pack(pady=(0, 12))

        # PRODUCTOS AGRUPADOS
        for categoria in categorias_disponibles:

            ctk.CTkLabel(
                zona_categorias,
                text=categoria,
                font=("Arial", 20, "bold")
            ).pack(anchor="w", padx=35, pady=(20, 5))

            productos_categoria = [
                producto for producto in despensa
                if productos.get(producto) == categoria
            ]

            if not productos_categoria:
                ctk.CTkLabel(
                    zona_categorias,
                    text="No hay productos en esta categoría.",
                    text_color="gray"
                ).pack(anchor="w", padx=45, pady=5)

            for producto in productos_categoria:

                fila = ctk.CTkFrame(zona_categorias)
                fila.pack(fill="x", padx=35, pady=3)

                ctk.CTkLabel(
                    fila,
                    text=producto,
                    font=("Arial", 15)
                ).pack(side="left", padx=15, pady=8)

                ctk.CTkLabel(
                    fila,
                    text=f"Cantidad: {despensa[producto]}",
                    font=("Arial", 15)
                ).pack(side="right", padx=15, pady=8)

# CAMBIAR CATEGORÍA
        marco_cambiar = ctk.CTkFrame(contenido)
        marco_cambiar.pack(fill="x", padx=35, pady=(30, 10))

        ctk.CTkLabel(
            marco_cambiar,
            text="Cambiar categoría de un producto",
            font=("Arial", 20, "bold")
        ).pack(pady=(15, 10))

        if despensa and categorias_disponibles:

            selector_producto = ctk.CTkOptionMenu(
                marco_cambiar,
                values=list(despensa.keys())
            )
            selector_producto.pack(pady=5)

            selector_nueva_categoria = ctk.CTkOptionMenu(
                marco_cambiar,
                values=categorias_disponibles
            )
            selector_nueva_categoria.pack(pady=5)

            mensaje_cambiar = ctk.CTkLabel(
                marco_cambiar,
                text=""
            )
            mensaje_cambiar.pack(pady=5)

            def guardar_cambio_categoria():

                producto = selector_producto.get()
                nueva_categoria = selector_nueva_categoria.get()

                datos = main.cargar_categorias()
                datos["productos"][producto] = nueva_categoria

                main.guardar_categorias(datos)

                mostrar_seccion("Categorías")

            boton_cambiar = ctk.CTkButton(
                marco_cambiar,
                text="Guardar cambio",
                command=guardar_cambio_categoria
            )
            boton_cambiar.pack(pady=(5, 15))

        else:
            ctk.CTkLabel(
                marco_cambiar,
                text="Necesitas productos y categorías disponibles."
            ).pack(pady=15)

        # CREAR NUEVA CATEGORÍA
        marco_crear = ctk.CTkFrame(contenido)
        marco_crear.pack(fill="x", padx=35, pady=15)

        ctk.CTkLabel(
            marco_crear,
            text="Crear nueva categoría",
            font=("Arial", 20, "bold")
        ).pack(pady=(15, 10))

        entrada_categoria = ctk.CTkEntry(
            marco_crear,
            placeholder_text="Ej. Mascotas"
        )
        entrada_categoria.pack(fill="x", padx=25, pady=5)

        mensaje_crear = ctk.CTkLabel(
            marco_crear,
            text=""
        )
        mensaje_crear.pack(pady=5)

        def crear_categoria():

            nombre = entrada_categoria.get().strip()

            if not nombre:
                mensaje_crear.configure(
                    text="Escribe un nombre para la categoría.",
                    text_color="red"
                )
                return

            datos = main.cargar_categorias()
            disponibles = datos["disponibles"]

            if any(
                nombre.casefold() == categoria.casefold()
                for categoria in disponibles
            ):
                mensaje_crear.configure(
                    text="Esa categoría ya existe.",
                    text_color="red"
                )
                return

            disponibles.append(nombre)

            main.guardar_categorias(datos)

            mostrar_seccion("Categorías")

        boton_crear = ctk.CTkButton(
            marco_crear,
            text="Crear categoría",
            command=crear_categoria
        )
        boton_crear.pack(pady=(5, 20))


# APARTADO CONSUMIR PRODUCTO
    elif seccion == "Consumir producto":

        titulo = ctk.CTkLabel(
            contenido,
            text="Consumir producto",
            font=("Arial", 28, "bold")
        )
        titulo.pack(pady=(40, 30))

        # Cargar inventario
        despensa = main.cargar_despensa()
        productos = list(despensa.keys())

        formulario = ctk.CTkFrame(contenido)
        formulario.pack(fill="x", padx=40, pady=10)

        # Selector de producto
        ctk.CTkLabel(
            formulario,
            text="Selecciona el producto",
            font=("Arial", 16)
        ).pack(anchor="w", padx=20, pady=(20, 5))

        if productos:
            selector_producto = ctk.CTkOptionMenu(
                formulario,
                values=productos
            )
            selector_producto.pack(anchor="w", padx=20, pady=5)
        else:
            selector_producto = None

        # Cantidad
        ctk.CTkLabel(
            formulario,
            text="Cantidad que deseas consumir",
            font=("Arial", 16)
        ).pack(anchor="w", padx=20, pady=(20, 5))

        entrada_cantidad = ctk.CTkEntry(
            formulario,
            placeholder_text="Ej. 2"
        )
        entrada_cantidad.pack(fill="x", padx=20, pady=5)

        # Mensaje
        mensaje = ctk.CTkLabel(
            formulario,
            text=""
        )
        mensaje.pack(pady=15)

        # Función para consumir
        def confirmar_consumo():

            if not productos:
                mensaje.configure(
                    text="No tienes productos en la despensa.",
                    text_color="red"
                )
                return

            producto = selector_producto.get()

            try:
                cantidad = int(entrada_cantidad.get())
            except ValueError:
                mensaje.configure(
                    text="Introduce una cantidad válida.",
                    text_color="red"
                )
                return

            if cantidad <= 0:
                mensaje.configure(
                    text="La cantidad debe ser mayor que cero.",
                    text_color="red"
                )
                return

            despensa_actual = main.cargar_despensa()

            if producto not in despensa_actual:
                mensaje.configure(
                    text="Ese producto ya no está en la despensa.",
                    text_color="red"
                )
                return

            if cantidad > despensa_actual[producto]:
                mensaje.configure(
                    text="No tienes tantas unidades disponibles.",
                    text_color="red"
                )
                return

            # Descontar unidades
            despensa_actual[producto] -= cantidad

            # Comprobar si se ha agotado
            if despensa_actual[producto] == 0:
                del despensa_actual[producto]

                mensaje.configure(
                    text=f"{producto} se ha agotado y se ha eliminado.",
                    text_color="green"
                )

            else:
                mensaje.configure(
                    text=f"Has consumido {cantidad} unidades de {producto}.",
                    text_color="green"
                )

            # Guardar inventario
            main.guardar_despensa(despensa_actual)

            entrada_cantidad.delete(0, "end")

            # Actualizar selector
            nuevos_productos = list(despensa_actual.keys())

            if nuevos_productos:
                selector_producto.configure(
                    values=nuevos_productos
                )
                selector_producto.set(nuevos_productos[0])
            else:
                selector_producto.configure(
                    values=["Sin productos"]
                )
                selector_producto.set("Sin productos")

        # Botón confirmar
        boton_consumir = ctk.CTkButton(
            formulario,
            text="Confirmar consumo",
            height=40,
            command=confirmar_consumo
        )
        boton_consumir.pack(pady=(10, 25))

        if not productos:
            selector_producto.configure(
                values=["Sin productos"]
            )
            selector_producto.set("Sin productos")

    
# APARTADO VER PRODUCTOS
    elif seccion == "Ver productos":

        titulo = ctk.CTkLabel(
            contenido,
            text="Inventario de productos",
            font=("Arial", 28, "bold")
        )
        titulo.pack(pady=(35, 20))

        # Cargar datos
        despensa = main.cargar_despensa()
        categorias = main.cargar_categorias()
        productos_categorias = categorias["productos"]

        # Contador de productos
        contador = ctk.CTkLabel(
            contenido,
            text=f"Productos registrados: {len(despensa)}",
            font=("Arial", 16)
        )
        contador.pack(pady=10)

        # Contenedor de la tabla
        tabla = ctk.CTkScrollableFrame(contenido)
        tabla.pack(fill="both", expand=True, padx=30, pady=15)

        # Encabezados
        encabezado = ctk.CTkFrame(tabla)
        encabezado.pack(fill="x", pady=5)

        ctk.CTkLabel(
            encabezado,
            text="Producto",
            font=("Arial", 15, "bold"),
            width=200
        ).pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(
            encabezado,
            text="Cantidad",
            font=("Arial", 15, "bold"),
            width=100
        ).pack(side="left", padx=10, pady=10)

        ctk.CTkLabel(
            encabezado,
            text="Categoría",
            font=("Arial", 15, "bold"),
            width=150
        ).pack(side="left", padx=10, pady=10)

        # Mostrar productos
        for nombre, cantidad in despensa.items():

            fila = ctk.CTkFrame(tabla)
            fila.pack(fill="x", pady=3)

            categoria = productos_categorias.get(nombre, "Sin categoría")

            ctk.CTkLabel(
                fila,
                text=nombre,
                width=200,
                anchor="w"
            ).pack(side="left", padx=10, pady=10)

            ctk.CTkLabel(
                fila,
                text=str(cantidad),
                width=100
            ).pack(side="left", padx=10, pady=10)

            ctk.CTkLabel(
                fila,
                text=categoria,
                width=150
            ).pack(side="left", padx=10, pady=10)

        if not despensa:
            ctk.CTkLabel(
                tabla,
                text="Todavía no tienes productos registrados."
            ).pack(pady=20)



# APARTADO LISTA DE COMPRA
    elif seccion == "Lista de compra":

        titulo = ctk.CTkLabel(
            contenido,
            text="Lista de la compra",
            font=("Arial", 28, "bold")
        )
        titulo.pack(pady=(35, 20))

        # Formulario para añadir productos
        formulario = ctk.CTkFrame(contenido)
        formulario.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(
            formulario,
            text="Añadir producto a la lista",
            font=("Arial", 18, "bold")
        ).pack(pady=(15, 10))

        # Campo del nombre
        entrada_producto = ctk.CTkEntry(
            formulario,
            placeholder_text="Nombre del producto",
            width=300
        )
        entrada_producto.pack(pady=10)

        # Campo de cantidad
        entrada_cantidad = ctk.CTkEntry(
            formulario,
            placeholder_text="Cantidad",
            width=300
        )
        entrada_cantidad.pack(pady=10)

        # Función para añadir productos
        def anadir_producto_lista():

            producto = entrada_producto.get().strip()
            cantidad_texto = entrada_cantidad.get().strip()

            if not producto:
                messagebox.showwarning(
                    "Aviso",
                    "Debes escribir el nombre del producto."
                )
                return

            try:
                cantidad = int(cantidad_texto)
            except ValueError:
                messagebox.showwarning(
                    "Aviso",
                    "Debes introducir una cantidad válida."
                )
                return

            if cantidad <= 0:
                messagebox.showwarning(
                    "Aviso",
                    "La cantidad debe ser mayor que cero."
                )
                return

            lista_compra = main.cargar_lista_compra()

            existente = main.buscar_producto(
                lista_compra, producto
            )

            if existente:
                lista_compra[existente] += cantidad
            else:
                lista_compra[producto] = cantidad

            main.guardar_lista_compra(lista_compra)

            entrada_producto.delete(0, "end")
            entrada_cantidad.delete(0, "end")

            messagebox.showinfo(
                "Producto añadido",
                f"{producto} se ha añadido a la lista de compra."
            )

        # Botón para añadir
        boton_anadir = ctk.CTkButton(
            formulario,
            text="Añadir a la lista",
            width=200,
            command=anadir_producto_lista
        )
        boton_anadir.pack(pady=(10, 20))

        # Sección de productos pendientes
        marco_lista = ctk.CTkFrame(contenido)
        marco_lista.pack(fill="both", expand=True, padx=30, pady=15)

        ctk.CTkLabel(
            marco_lista,
            text="Productos pendientes de compra",
            font=("Arial", 20, "bold")
        ).pack(pady=15)

        def actualizar_lista_compra():

            # Eliminar las filas anteriores
            for elemento in marco_lista.winfo_children():
                if elemento != marco_lista.winfo_children()[0]:
                    elemento.destroy()

            # Cargar los productos actualizados
            lista_compra = main.cargar_lista_compra()

            if lista_compra:

                for producto, cantidad in lista_compra.items():

                    fila = ctk.CTkFrame(marco_lista)
                    fila.pack(fill="x", padx=20, pady=5)

                    ctk.CTkLabel(
                        fila,
                        text=producto
                    ).pack(side="left", padx=15, pady=10)

                    ctk.CTkLabel(
                        fila,
                        text=f"Cantidad: {cantidad}"
                    ).pack(side="right", padx=15, pady=10)

            else:
                ctk.CTkLabel(
                    marco_lista,
                    text="No tienes productos pendientes de compra.",
                    text_color="gray"
                ).pack(pady=15)

        # Cargar productos de la lista de compra
        lista_compra = main.cargar_lista_compra()

        if lista_compra:

            for producto, cantidad in lista_compra.items():

                fila = ctk.CTkFrame(marco_lista)
                fila.pack(fill="x", padx=20, pady=5)

                ctk.CTkLabel(
                    fila,
                    text=producto,
                    font=("Arial", 16)
                ).pack(side="left", padx=15, pady=10)

                ctk.CTkLabel(
                    fila,
                    text=f"Cantidad: {cantidad}",
                    font=("Arial", 16)
                ).pack(side="right", padx=15, pady=10)

        else:

            ctk.CTkLabel(
                marco_lista,
                text="No tienes productos pendientes de compra.",
                text_color="gray"
            ).pack(pady=15)


    else:

            titulo_seccion = ctk.CTkLabel(
                contenido,
                text=seccion,
                font=("Arial", 28, "bold")
            )
            titulo_seccion.pack(pady=(60, 20))

            descripcion = ctk.CTkLabel(
                contenido,
                text=f"Bienvenido al apartado: {seccion}",
                font=("Arial", 16)
            )
            descripcion.pack()

# Título del menú
titulo = ctk.CTkLabel(
    menu,
    text="MI DESPENSA",
    font=("Arial", 24, "bold")
)
titulo.pack(pady=(30, 40))

# Opciones del menú
opciones = [
    "Inicio",
    "Ver productos",
    "Añadir producto",
    "Consumir producto",
    "Lista de compra",
    "Reposición",
    "Categorías"
]

# Crear botones
for opcion in opciones:

    boton = ctk.CTkButton(
        menu,
        text=opcion,
        height=40,
        command=lambda seccion=opcion: mostrar_seccion(seccion)
    )

    boton.pack(fill="x", padx=15, pady=6)


# Mostrar inicio al abrir la aplicación
mostrar_seccion("Inicio")

# Ejecutar aplicación
app.mainloop()
