import tkinter as tk
from tkinter import messagebox
import tkinter.scrolledtext as st
from Procesador import Procesador



metacaracteres = [
    '+',             # Cerradura positiva (Repetición 1 o más veces)
    'λ',             # epsilon
    ',', '|',        # OR (Uno u otro)
    '.',             # Concatenación
    '*',             # Cerradura de Kleene (Repetición 0 o más veces)
    '[', ']',        # Agrupación
    '(', ')',        # Agrupación
    '?',             # 1 o ninguno (Opción)
    '^'              # 1 o ninguno
    ]

subcadenas_np = [
    '++', ',,', '||',
    '..',
    '**',
    '^+^',
    '??',
    '^^',
    ',+', ',|', ',*',',.',
    '|+', '|,', '|*', '|,', '|.',
    '.+', ',.|', '.*', '.,', '.^', '.?', '()'
    '(*', '(+', '(?', '(^', '(|', '(.', '(,',
    '|)', '.)', ',)',
    
]
# ======================================================================================================================


# =================================VALIDACIÓN===========================================================================

def validar_metacaracteres(er, metacaracteres_permitidos):
    for caracter in er:
        if not caracter.isalnum() and caracter not in metacaracteres_permitidos:
            return False, caracter
    return True, ""

def validar_subcadenas(er, no_permitido):
    for subcadena in no_permitido:
        if subcadena in er:
            return False, subcadena
    return True, ""

def validar_parentesis(er):
    pila = []
    for caracter in er:
        #Si hay un parentesis de apertura lo metemos a la pila
        if caracter in "([":
            pila.append(caracter)
        #Si hay un parentesis de cierre buscamos su apertura
        elif caracter in ")]":
            if len(pila) > 0:
                pila.pop()
            else:
                return False, "Se encontró ')' o ']' sin su respectiva apertura"

    if len(pila) == 0:
        return True, ""
    return False, "Faltó cerrar uno o más paréntesis o llaves '(' o '['"

# ======================================================================================================================


# =================================INTERFAZ GRÁFICA=====================================================================
def capturar_er():
    pantalla = tk.Toplevel(ventana)
    pantalla.title("Entrada de Expresión")
    pantalla.geometry("400x250")

    tk.Label(pantalla, text="Ingresa la expresión regular:", font=("Arial", 10)).pack(pady=(15, 5))
    entrada = tk.Entry(pantalla, width=40, font=("Arial", 12))
    entrada.pack(pady=5)
    tk.Label(pantalla, text="Metacaracteres (Copia y pega):", font=("Arial", 10)).pack(pady=(15, 5))

    copiar_meta = tk.Entry(pantalla, width=40, font=("Arial", 12), justify='center')
    copiar_meta.insert(0, "+ , | . * ^+ [ ] ( ) ? ^ λ")
    copiar_meta.config(state="readonly")
    copiar_meta.pack(pady=10)

    resultado = []

    def confirmar(event=None):
        resultado.append(entrada.get())
        pantalla.destroy()

    def cancelar(event=None):
        resultado.append(None)
        pantalla.destroy()

    marco_botones = tk.Frame(pantalla)
    marco_botones.pack(pady=15)
    tk.Button(marco_botones, text="Aceptar", command=confirmar, width=10).pack(side=tk.LEFT, padx=10)
    tk.Button(marco_botones, text="Cancelar", command=cancelar, width=10).pack(side=tk.RIGHT, padx=10)
    pantalla.grab_set()
    ventana.wait_window(pantalla)

    return resultado[0] if resultado else None


def resultados_er(elementos, er):
    ventana_res = tk.Toplevel(ventana)
    ventana_res.title("Resultados del AFND")
    ventana_res.geometry("450x500")

    tk.Label(ventana_res, text=f"Expresión evaluada:\n{er}", font=("Arial", 12, "bold")).pack(pady=10)

    texto = st.ScrolledText(ventana_res, width=50, height=20, font=("Courier New", 10))
    texto.pack(padx=15, pady=10, fill=tk.BOTH, expand=True)

    contenido = (
        "--- Componentes del AFND ---\n"
        "K (Estados):  "+str(elementos[3])+"\n"
        "Σ (Alfabeto): "+str(elementos[0])+"\n"
        "F (Estados Finales): q"+str(elementos[2])+"\n"
        "S (Estado Inicial): q"+str(elementos[1])+"\n\n"
        "Funciones de transición (Tabla):\n"
        "|   q   |   σ     | δ(q,σ) \n"
         "--------------------------\n"
    )

    tr = "".join(elementos[4])
    contenido = contenido + tr

    texto.insert(tk.INSERT, contenido)
    texto.configure(state='disabled')
    tk.Button(ventana_res, text="Cerrar", command=ventana_res.destroy, width=15).pack(pady=10)

# ======================================================================================================================


# =================================CAPTURA DE DATOS=====================================================================
ventana = tk.Tk()
ventana.withdraw()

while True:
    er_input = capturar_er()

    if er_input is None or er_input.lower() == 'salir':
        break
    er_input = er_input.replace(" ", "")

    if not er_input:
        messagebox.showwarning("Error", "El campo está vacío")
        continue

    meta_valido, meta_invalido = validar_metacaracteres(er_input, metacaracteres)
    if not meta_valido:
        messagebox.showerror("Error: ", f"Metacaracter no válido encontrado: '{meta_invalido}'")
        continue

    cadena_valida, cadena_invalida = validar_subcadenas(er_input, subcadenas_np)
    if not cadena_valida:
        messagebox.showerror("Error: ", f"Secuencia repetida no permitida: '{cadena_invalida}'")
        continue

    parentesis_validos, error_parentesis = validar_parentesis(er_input)
    if not parentesis_validos:
        messagebox.showerror("Error: ", error_parentesis)
        continue

    proc = Procesador(er_input)
    elementos = proc.obtener_elementos_automata()

    resultados_er(elementos, er_input)
    ventana.wait_window(ventana.winfo_children()[-1])