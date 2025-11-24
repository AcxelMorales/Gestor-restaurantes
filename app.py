import tkinter as tk
import random
import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

operador = ''
precios_comida = [1.32, 1.65, 2.31, 3.22, 1.22, 1.99, 2.05, 2.65]
precios_bebida = [0.25, 0.99, 1.21, 1.54, 1.08, 1.10, 2.00, 1.58]
precios_postres = [1.54, 1.68, 1.32, 1.97, 2.55, 2.14, 1.94, 1.74]

def click_boton(numero) -> None:
    global operador
    operador = operador + numero
    visor_calculadora.delete(0, tk.END)
    visor_calculadora.insert(tk.END, operador)

def borrar() -> None:
    global operador
    operador = ''
    visor_calculadora.delete(0, tk.END)

def obtener_resultado() -> None:
    global operador
    resultado = str(eval(operador))
    visor_calculadora.delete(0, tk.END)
    visor_calculadora.insert(0, resultado)
    operador = ''

def _procesar_categoria(variables, cuadros, textos) -> None:
    for var, cuadro, texto in zip(variables, cuadros, textos):
        if var.get() == 1:
            cuadro.config(state=tk.NORMAL)
            if cuadro.get() == '0':
                cuadro.delete(0, tk.END)
            cuadro.focus()
        else:
            cuadro.config(state=tk.DISABLED)
            texto.set('0')

def revisar_check() -> None:
    _procesar_categoria(variable_comida, cuadros_comida, textos_comida)
    _procesar_categoria(variable_bebida, cuadros_bebida, textos_bebida)
    _procesar_categoria(variable_postre, cuadros_postre, textos_postre)

def solo_numeros(valor) -> None:
    return valor.isdigit() or valor == ""

def _subtotal(textos, precios):
    total = 0
    for t, p in zip(textos, precios):
        try:
            total += float(t.get()) * p
        except ValueError:
            total += 0
    return total

def total_final() -> None:
    sub_total_comida = _subtotal(textos_comida, precios_comida)
    sub_total_bebida = _subtotal(textos_bebida, precios_bebida)
    sub_total_postre = _subtotal(textos_postre, precios_postres)

    subtotal = sub_total_comida + sub_total_bebida + sub_total_postre
    impuestos = subtotal * 0.07
    total_pagar = subtotal + impuestos

    var_costo_comida.set(f'$ {sub_total_comida:.2f}')
    var_costo_bebida.set(f'$ {sub_total_bebida:.2f}')
    var_costo_postre.set(f'$ {sub_total_postre:.2f}')
    var_subtotal.set(f'$ {subtotal:.2f}')
    var_impuesto.set(f'$ {impuestos:.2f}')
    var_total.set(f'$ {total_pagar:.2f}')

def recibo() -> None:
    """Genera y muestra el recibo de compra en el widget de texto."""
    try:
        texto_recibo.delete(1.0, tk.END)

        # Generar encabezado
        encabezado = _generar_encabezado()
        texto_recibo.insert(tk.END, encabezado)

        # Generar listado de items con validación
        items = _generar_listado_items()
        if not items:
            texto_recibo.insert(tk.END, 'No hay items en el pedido\n')
        else:
            texto_recibo.insert(tk.END, items)

        # Generar totales
        totales = _generar_totales()
        texto_recibo.insert(tk.END, totales)

        # Pie del recibo
        texto_recibo.insert(tk.END, '*' * 78 + '\n')
        texto_recibo.insert(tk.END, 'Lo esperamos pronto :D')

    except Exception as e:
        texto_recibo.insert(tk.END, f'Error al generar recibo: {str(e)}')


def _generar_encabezado() -> str:
    """Genera el encabezado del recibo con número y fecha."""
    numero_recibo = f'N# - {random.randint(1000, 9999)}'
    fecha = datetime.datetime.now()
    fecha_recibo = fecha.strftime('%d/%m/%Y - %H:%M')

    encabezado = (
        f'Datos:\t{numero_recibo}\t\t{fecha_recibo}\n'
        f'{"*" * 78}\n'
        f'Items\t\tCant\tCosto Items\n'
        f'{"-" * 78}\n'
    )
    return encabezado


def _generar_listado_items() -> str:
    """Genera el listado de items con validación de datos."""
    categorias = [
        (textos_comida, lista_comidas, precios_comida),
        (textos_bebida, lista_bebidas, precios_bebida),
        (textos_postre, lista_postres, precios_postres)
    ]

    lineas = []
    for textos, nombres, precios in categorias:
        for i, texto in enumerate(textos):
            try:
                cantidad = int(texto.get())
                if cantidad > 0:
                    nombre = nombres[i]
                    precio = precios[i]
                    subtotal = cantidad * precio
                    lineas.append(f'{nombre}\t\t{cantidad}\t$ {subtotal:.2f}\n')
            except (ValueError, AttributeError):
                continue

    return ''.join(lineas)

def _generar_totales() -> str:
    """Genera la sección de totales y subtotales."""
    totales = (
        f'{"-" * 78}\n'
        f' Costo de la comida: \t\t\t{var_costo_comida.get()}\n'
        f' Costo de la bebida: \t\t\t{var_costo_bebida.get()}\n'
        f' Costo de los postres: \t\t\t{var_costo_postre.get()}\n'
        f'{"-" * 78}\n'
        f' Subtotal: \t\t\t{var_subtotal.get()}\n'
        f' Impuesto: \t\t\t{var_impuesto.get()}\n'
        f' Total: \t\t\t{var_total.get()}\n'
    )
    return totales

def guardar() -> None:
    """Guarda el recibo con validación completa y múltiples opciones."""
    try:
        # Validar contenido
        info_recibo = texto_recibo.get(1.0, tk.END).strip()

        if not info_recibo:
            messagebox.showwarning('Advertencia', 'No hay contenido para guardar')
            return

        # Generar nombre con timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_sugerido = f'recibo_{timestamp}.txt'

        # Diálogo de guardado
        ruta = filedialog.asksaveasfilename(
            defaultextension='.txt',
            initialfile=nombre_sugerido,
            filetypes=[
                ('Archivo de texto', '*.txt'),
                ('Todos los archivos', '*.*')
            ],
            title='Guardar recibo como'
        )

        if not ruta:
            return

        # Guardar archivo con encoding UTF-8
        Path(ruta).write_text(info_recibo, encoding='utf-8')

        # Confirmación con nombre de archivo
        nombre_archivo = Path(ruta).name
        messagebox.showinfo(
            'Guardado exitoso',
            f'El recibo "{nombre_archivo}" ha sido guardado correctamente'
        )

    except PermissionError:
        messagebox.showerror(
            'Error de permisos',
            'No tiene permisos para guardar en esta ubicación.\n'
            'Por favor, elija otra carpeta.'
        )
    except OSError as e:
        messagebox.showerror('Error de sistema', f'No se pudo guardar el archivo:\n{str(e)}')
    except Exception as e:
        messagebox.showerror('Error', f'Error inesperado:\n{str(e)}')

    messagebox.showinfo('Información', 'Su recibo a sido guardado')

def resetear() -> None:
    """
    Resetea todos los campos del formulario a sus valores iniciales.
    Versión optimizada sin duplicación de código.
    """
    try:
        texto_recibo.delete(1.0, tk.END)

        # Definir todas las categorías en una estructura
        categorias = [
            (textos_comida, cuadros_comida, variable_comida),
            (textos_bebida, cuadros_bebida, variable_bebida),
            (textos_postre, cuadros_postre, variable_postre)
        ]

        # Resetear todas las categorías con un solo bucle
        for textos, cuadros, variables in categorias:
            # Resetear textos a '0'
            for texto in textos:
                texto.set('0')

            # Deshabilitar cuadros de entrada
            for cuadro in cuadros:
                cuadro.config(state=tk.DISABLED)

            # Resetear variables a 0
            for variable in variables:
                variable.set(0)

        # Resetear todas las variables de totales a cadena vacía
        variables_totales = [
            var_costo_comida,
            var_costo_bebida,
            var_costo_postre,
            var_subtotal,
            var_impuesto,
            var_total
        ]

        for var in variables_totales:
            var.set('')

    except tk.TclError as e:
        print(f"Error de Tkinter al resetear: {e}")
    except AttributeError as e:
        print(f"Error: Variable o widget no encontrado: {e}")
    except Exception as e:
        print(f"Error inesperado al resetear: {e}")

# Inicializar app
app = tk.Tk()

validacion_numeros = app.register(solo_numeros)

# Tamaño de la ventana
app.geometry('1380x630+0+0')

# Evitar mover tamaño
app.resizable(False, False)

# Titulo de la ventana
app.title('Gestor de restaurantes')

# Color de fondo
app.config(bg='burlywood')

# Panel superior
panel_superior = tk.Frame(app, bd=1, relief=tk.FLAT, bg='burlywood')
panel_superior.pack(side='top', fill='x')

titulo = tk.Label(panel_superior, text='Sistema de facturación', fg='azure4', font=('Dosis', 58), bg='burlywood')
titulo.pack(expand=True, pady=1)

# Borde inferior blanco
borde_inferior = tk.Frame(panel_superior, bg='white', height=2)
borde_inferior.pack(fill='x')

# Panel izquierdo
panel_izquierdo = tk.Frame(app, bd=1, relief=tk.FLAT)
panel_izquierdo.pack(side=tk.LEFT)

# Panel costos
panel_costos = tk.Frame(panel_izquierdo, bd=1, relief=tk.FLAT, bg='azure4')
panel_costos.pack(side=tk.BOTTOM)

# Panel comidas
panel_comidas = tk.LabelFrame(panel_izquierdo, text='Comida', font=('Dosis', 19, 'bold'), bd=1, relief=tk.FLAT, fg='azure4')
panel_comidas.pack(side=tk.LEFT)

# Panel bebidas
panel_bebidas = tk.LabelFrame(panel_izquierdo, text='Bebidas', font=('Dosis', 19, 'bold'), bd=1, relief=tk.FLAT, fg='azure4')
panel_bebidas.pack(side=tk.LEFT)

# Panel postres
panel_postres = tk.LabelFrame(panel_izquierdo, text='Postres', font=('Dosis', 19, 'bold'), bd=1, relief=tk.FLAT, fg='azure4')
panel_postres.pack(side=tk.LEFT)

# Panel derecha
panel_derecha = tk.Frame(app, bd=1, relief=tk.FLAT)
panel_derecha.pack(side=tk.RIGHT)

# Panel calculadora
panel_calculadora = tk.Frame(panel_derecha, bd=1, relief=tk.FLAT, bg='burlywood')
panel_calculadora.pack()

# Panel recibo
panel_recibo = tk.Frame(panel_derecha, bd=1, relief=tk.FLAT, bg='burlywood')
panel_recibo.pack()

# Panel botones
panel_botones = tk.Frame(panel_derecha, bd=1, relief=tk.FLAT, bg='burlywood')
panel_botones.pack()

# Lista de productos
lista_comidas = ['pollo', 'res', 'cordero', 'salmon', 'kebab', 'hotdog', 'torta', 'pizza']
lista_bebidas = ['agua', 'soda', 'jugo', 'cola', 'vino', 'cerveza', 'té', 'cafe']
lista_postres = ['helado', 'fruta', 'brownies', 'flan', 'mousse', 'pastel', 'pie', 'rollos']

# Generar items comida
variable_comida = []
variable_bebida = []
variable_postre = []
contador_comida = 0
contador_bebida = 0
contador_postre = 0
cuadros_comida = []
textos_comida = []
cuadros_bebida = []
textos_bebida = []
cuadros_postre = []
textos_postre = []

for comida in lista_comidas:
    # Crear checkbutton
    variable_comida.append('')
    variable_comida[contador_comida] = tk.IntVar()

    comida = tk.Checkbutton(panel_comidas, text=comida.title(), font=('Dosis', 19, 'bold'), onvalue=1, offvalue=0, variable=variable_comida[contador_comida], command=revisar_check)
    comida.grid(row=contador_comida, column=0, sticky=tk.W)

    # Crear cuadros de entrada
    cuadros_comida.append('')
    textos_comida.append('')

    textos_comida[contador_comida] = tk.StringVar()
    textos_comida[contador_comida].set('0')

    cuadros_comida[contador_comida] = tk.Entry(panel_comidas, font=('Dosis', 18, 'bold'), bd=1, width=6, state='disabled', textvariable=textos_comida[contador_comida], validate='key', validatecommand=(validacion_numeros, '%P'))
    cuadros_comida[contador_comida].grid(row=contador_comida, column=1)

    contador_comida += 1

for bebida in lista_bebidas:
    variable_bebida.append('')
    variable_bebida[contador_bebida] = tk.IntVar()

    bebida = tk.Checkbutton(panel_bebidas, text=bebida.title(), font=('Dosis', 19, 'bold'), onvalue=1, offvalue=0, variable=variable_bebida[contador_bebida], command=revisar_check)
    bebida.grid(row=contador_bebida, column=0, sticky=tk.W)

    # Crear cuadros de entrada
    cuadros_bebida.append('')
    textos_bebida.append('')

    textos_bebida[contador_bebida] = tk.StringVar()
    textos_bebida[contador_bebida].set('0')

    cuadros_bebida[contador_bebida] = tk.Entry(panel_bebidas, font=('Dosis', 18, 'bold'), bd=1, width=6, state='disabled', textvariable=textos_bebida[contador_bebida], validate='key', validatecommand=(validacion_numeros, '%P'))
    cuadros_bebida[contador_bebida].grid(row=contador_bebida, column=1)

    contador_bebida += 1

for postre in lista_postres:
    variable_postre.append('')
    variable_postre[contador_postre] = tk.IntVar()

    postre = tk.Checkbutton(panel_postres, text=postre.title(), font=('Dosis', 19, 'bold'), onvalue=1, offvalue=0, variable=variable_postre[contador_postre], command=revisar_check)
    postre.grid(row=contador_postre, column=0, sticky=tk.W)

    # Crear cuadros de entrada
    cuadros_postre.append('')
    textos_postre.append('')

    textos_postre[contador_postre] = tk.StringVar()
    textos_postre[contador_postre].set('0')

    cuadros_postre[contador_postre] = tk.Entry(panel_postres, font=('Dosis', 18, 'bold'), bd=1, width=6, state='disabled', textvariable=textos_postre[contador_postre], validate='key', validatecommand=(validacion_numeros, '%P'))
    cuadros_postre[contador_postre].grid(row=contador_postre, column=1)

    contador_postre += 1

var_costo_comida = tk.StringVar()
var_costo_bebida = tk.StringVar()
var_costo_postre = tk.StringVar()
var_subtotal = tk.StringVar()
var_impuesto = tk.StringVar()
var_total = tk.StringVar()

costo_comida = tk.Label(panel_costos, text='Costo comida', font=('Dosis', 12, 'bold'), bg='azure4', fg='white')
costo_comida.grid(row=0, column=0, padx=41)
texto_costo_comida = tk.Entry(panel_costos, font=('Dosis', 12, 'bold'), bd=1, width=10, state='readonly', textvariable=var_costo_comida)
texto_costo_comida.grid(row=0, column=1, padx=41)

costo_bebida = tk.Label(panel_costos, text='Costo bebida', font=('Dosis', 12, 'bold'), bg='azure4', fg='white')
costo_bebida.grid(row=1, column=0, padx=41)
texto_costo_bebida = tk.Entry(panel_costos, font=('Dosis', 12, 'bold'), bd=1, width=10, state='readonly', textvariable=var_costo_bebida)
texto_costo_bebida.grid(row=1, column=1, padx=41)

costo_postre = tk.Label(panel_costos, text='Costo postre', font=('Dosis', 12, 'bold'), bg='azure4', fg='white')
costo_postre.grid(row=2, column=0, padx=41)
texto_costo_postre = tk.Entry(panel_costos, font=('Dosis', 12, 'bold'), bd=1, width=10, state='readonly', textvariable=var_costo_postre)
texto_costo_postre.grid(row=2, column=1, padx=41)

subtotal = tk.Label(panel_costos, text='Subtotal', font=('Dosis', 12, 'bold'), bg='azure4', fg='white')
subtotal.grid(row=0, column=2, padx=41)
texto_subtotal = tk.Entry(panel_costos, font=('Dosis', 12, 'bold'), bd=1, width=10, state='readonly', textvariable=var_subtotal)
texto_subtotal.grid(row=0, column=3, padx=41)

impuesto = tk.Label(panel_costos, text='Impuesto', font=('Dosis', 12, 'bold'), bg='azure4', fg='white')
impuesto.grid(row=1, column=2, padx=41)
texto_impuesto = tk.Entry(panel_costos, font=('Dosis', 12, 'bold'), bd=1, width=10, state='readonly', textvariable=var_impuesto)
texto_impuesto.grid(row=1, column=3, padx=41)

total = tk.Label(panel_costos, text='Total', font=('Dosis', 12, 'bold'), bg='azure4', fg='white')
total.grid(row=2, column=2, padx=41)
texto_total = tk.Entry(panel_costos, font=('Dosis', 12, 'bold'), bd=1, width=10, state='readonly', textvariable=var_total)
texto_total.grid(row=2, column=3, padx=41)

# Botones
botones = ['Total', 'Recibo', 'Guardar', 'Resetear']
botones_creados = []
columnas = 0

for boton in botones:
    boton = tk.Button(panel_botones, text=boton.title(), font=('Dosis', 14, 'bold'), fg='white', bg='azure4', bd=1, width=9)
    botones_creados.append(boton)
    boton.grid(row=0, column=columnas)
    columnas += 1

botones_creados[0].config(command=total_final)
botones_creados[1].config(command=recibo)
botones_creados[2].config(command=guardar)
botones_creados[3].config(command=resetear)

# Recibo
texto_recibo = tk.Text(panel_recibo, font=('Dosis', 12, 'bold'), bd=1, width=53, height=10)
texto_recibo.grid(row=0, column=0)

# Calculadora
visor_calculadora = tk.Entry(panel_calculadora, font=('Dosis', 16, 'bold'), width=42, bd=1)
visor_calculadora.grid(row=0, column=0, columnspan=4)

botones_calculadora = ['7', '8', '9', '+', '4', '5', '6', '-', '1', '2', '3', 'X', 'R', 'B', '0', '/']
botones_guardados = []
fila = 1
columna = 0

for boton in botones_calculadora:
    boton = tk.Button(panel_calculadora, text=boton.title(), font=('Dosis', 16, 'bold'), fg='white', bg='azure4', bd=1, width=8)
    botones_guardados.append(boton)
    boton.grid(row=fila, column=columna)

    if columna == 3:
        fila += 1

    columna += 1
    if columna == 4:
        columna = 0

botones_guardados[0].config(command=lambda: click_boton('7'))
botones_guardados[1].config(command=lambda: click_boton('8'))
botones_guardados[2].config(command=lambda: click_boton('9'))
botones_guardados[3].config(command=lambda: click_boton('+'))
botones_guardados[4].config(command=lambda: click_boton('4'))
botones_guardados[5].config(command=lambda: click_boton('5'))
botones_guardados[6].config(command=lambda: click_boton('6'))
botones_guardados[7].config(command=lambda: click_boton('-'))
botones_guardados[8].config(command=lambda: click_boton('1'))
botones_guardados[9].config(command=lambda: click_boton('2'))
botones_guardados[10].config(command=lambda: click_boton('3'))
botones_guardados[11].config(command=lambda: click_boton('*'))
botones_guardados[12].config(command=obtener_resultado)
botones_guardados[13].config(command=borrar)
botones_guardados[14].config(command=lambda: click_boton('0'))
botones_guardados[15].config(command=lambda: click_boton('/'))

# Evitar que la pantalla se cierre
app.mainloop()
