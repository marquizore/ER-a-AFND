class Procesador:


    def __init__(self, expresion):
        self.expresion = self.ajuste_ER(expresion)
        self.metacaracteres  = [
                                    '+',            # Cerradura positiva (Repetición 1 o más veces)
                                    'λ',  # epsilon
                                    ',', '|',   # OR (Uno u otro)
                                    '.',             # Concatenación
                                    '*',             # Cerradura de Kleene (Repetición 0 o más veces)
                                    '[', ']',        # Agrupación
                                    '(', ')',        # Agrupación
                                    '?',             # 1 o ninguno (Opción)
                                    '^'              # 1 o ninguno
                                ]
        self.contador = 2

#===============OBTENCION DE ELEMENTOS BASICOS==========================================================================

    def obtener_alfabeto(self):
        exp = self.expresion
        for metac in self.metacaracteres:
            exp = exp.replace(metac, "")
        alfabeto = set(exp)
        return sorted(alfabeto)

    def obtener_conjunto_estados(self, nodos):
        estados = []
        for nodo in nodos:
            estados.append(nodo[0])
        return estados

#=======================================================================================================================


#===================================MODIFICACION DE ER==================================================================

    def ajuste_ER(self, ER):
        ER = ER.replace('?', 'λ')
        ER = ER.replace('^', 'λ')
        ER = ER.replace(',', '|')
        ER = ER.replace('[', '(')
        ER = ER.replace(']', ')')
        return ER

    def concatenacion_explicita(self, ER):
        exp = ER
        res = []
        no_concatenables_c = {'(', '|', '.', 'λ'}
        no_concatenables_c2 = {')', '|', '+', '.', '*', 'λ'}

        for i in range(len(exp)):
            c = exp[i]
            res.append(c)

            if i + 1 < len(exp):
                c2 = exp[i + 1]
                if c not in no_concatenables_c and c2 not in no_concatenables_c2:
                    res.append('.')


        return "".join(res)

    def separar_operador(self, ER, operador='.'):
        sub_expresiones = []
        exp_actual = ""
        nivel_parentesis = 0

        for char in ER:
            if char == "(":
                nivel_parentesis += 1
            elif char == ")":
                nivel_parentesis -= 1

            if char == operador and nivel_parentesis == 0:
                sub_expresiones.append(exp_actual)
                exp_actual = ""
            else:
                exp_actual += char

        if exp_actual:
            sub_expresiones.append(exp_actual)

        return sub_expresiones

    def reduccion_parentesis(self, ER):
        while len(ER) >= 2 and ER[0] == '(' and ER[-1] == ')':
            nivel = 0
            es_envolvente = True
            for i, char in enumerate(ER):
                if char == '(':
                    nivel += 1
                elif char == ')':
                    nivel -= 1
                if nivel == 0 and i < (len(ER) - 1):
                    es_envolvente = False
                    break

            if es_envolvente:
                ER = ER[1:-1]
            else:
                break
        return ER

    def aplicar_ajuste_parentesis(self, nodos):
        for nodo in nodos:
            for i, transicion in enumerate(nodo[1]):
                exp_ajustada = self.reduccion_parentesis(transicion[0])
                nodo[1][i] = (exp_ajustada,) + transicion[1:]
        return nodos

# ======================================================================================================================


#=====================================COMPROBACIONES====================================================================


    def es_grafo_final(self, nodos):
        for nodo in nodos:
            for transicion in nodo[1]:
                if len(transicion[0]) > 1:
                    return False
        return True

# ======================================================================================================================


#==================================OPERACIONES BASICAS==================================================================

    def crear_nodo(self, id_estado, relaciones):
        nodo = [id_estado, relaciones]
        return nodo

    def transformacion_concatenacion(self, ER1, ER2, estado_transicion): #crea nodo intermedio, modifica el primer nodo
        transicion_modificada = (ER1, self.contador)
        nodo_intermedio = self.crear_nodo(self.contador, [(ER2, estado_transicion)])
        self.contador += 1
        return transicion_modificada, nodo_intermedio

    def transformacion_or(self, ER1, ER2, estado_transicion): #no crea nodos, solo trancisiones
        transicion1 = (ER1, estado_transicion)
        transicion2 = (ER2, estado_transicion)
        return transicion1, transicion2

    def transformacion_kleene(self, ER, estado_transicion): #crea un nodo y una transicion, no altera la existente
        #basandome en los apuntes recibo i
        nuevo_nodo = self.crear_nodo(self.contador, [("λ", estado_transicion), (ER, self.contador)])
        transicion_entrada = ("λ", self.contador)
        self.contador += 1
        return nuevo_nodo, transicion_entrada

    def cerradura_positiva(self, ER, estado_transicion):  # crea un nodo y una transicion, no altera la existente
        # basandome en los apuntes recibo i
        transicion_entrada = (ER, self.contador)
        id_nodo_1 = self.contador
        self.contador += 1
        nodo2, transcion_nodo1 = self.transformacion_kleene(ER, estado_transicion)
        nodo1 = self.crear_nodo(id_nodo_1, [transcion_nodo1])
        return nodo1, nodo2, transicion_entrada

# ======================================================================================================================


# =================================CALCULO DE TABLA DE RELACIONES=======================================================

    def agregar_nodos_inicial_final(self):
        afn = []
        exp = self.expresion
        relacion_inicial = [(exp, 1)]
        relacion_final = [("", "")]
        inicial = self.crear_nodo(0, relacion_inicial)
        final = self.crear_nodo(1, relacion_final)
        afn.append(inicial)
        afn.append(final)
        return afn

    def obtener_grafo_desconcatenado(self, nodos):
        bandera = True
        grafo_ajustado = self.aplicar_ajuste_parentesis(nodos)
        while bandera:
            bandera = False

            for nodo in grafo_ajustado:
                for i, transicion in enumerate(nodo[1]):
                    estado_destino = transicion[1]

                    if len(self.separar_operador(transicion[0], '|'))>1:
                        continue
                    ER_concatenada = self.concatenacion_explicita(transicion[0])
                    sub_expresiones = self.separar_operador(ER_concatenada)


                    if len(sub_expresiones) > 1:
                        ER1 = sub_expresiones[0]
                        ER2 = ".".join(sub_expresiones[1:])
                        nueva_transicion, nuevo_nodo = self.transformacion_concatenacion(ER1, ER2, estado_destino)
                        nodo[1][i] = nueva_transicion
                        grafo_ajustado.append(nuevo_nodo)

                        bandera = True
                        break

                    if bandera:
                        break

                if bandera:
                    grafo_ajustado = self.aplicar_ajuste_parentesis(grafo_ajustado)
                    break

        return grafo_ajustado

    def aplicar_transformacion_or(self, nodos):
        grafo_ajustado = self.aplicar_ajuste_parentesis(nodos)
        bandera = True

        while bandera:
            bandera = False

            for nodo in grafo_ajustado:
                for i, transicion in enumerate(nodo[1]):
                    estado_destino = transicion[1]
                    er_actual = transicion[0]

                    sub_expresiones = self.separar_operador(er_actual, '|')

                    if len(sub_expresiones) > 1:
                        ER1 = sub_expresiones[0]
                        ER2 = "|".join(sub_expresiones[1:])
                        transicion1, transicion2 = self.transformacion_or(ER1, ER2, estado_destino)
                        nodo[1][i] = transicion1
                        nodo[1].append(transicion2)
                        bandera = True
                        break
                    if bandera:
                        break
                if bandera:
                    grafo_ajustado = self.aplicar_ajuste_parentesis(grafo_ajustado)
                    break
        return grafo_ajustado

    def aplicar_kleene(self, nodos):
        grafo_ajustado = self.aplicar_ajuste_parentesis(nodos)
        bandera = True

        while bandera:
            bandera = False

            for nodo in grafo_ajustado:
                for i, transicion in enumerate(nodo[1]):
                    estado_destino = transicion[1]
                    er_actual = transicion[0]
                    if len(self.separar_operador(er_actual, '|')) > 1:
                        continue
                    if len(er_actual) > 1 and er_actual.endswith('*'):
                        ER = er_actual[:-1]
                        nuevo_nodo, trans_entrada = self.transformacion_kleene(ER, estado_destino)
                        nodo[1][i] = trans_entrada
                        grafo_ajustado.append(nuevo_nodo)
                        bandera = True
                        break
                    if bandera:
                        break
                if bandera:
                    grafo_ajustado = self.aplicar_ajuste_parentesis(grafo_ajustado)
                    break
        return grafo_ajustado

    def aplicar_positiva(self, nodos):
        grafo_ajustado = self.aplicar_ajuste_parentesis(nodos)
        bandera = True

        while bandera:
            bandera = False

            for nodo in grafo_ajustado:
                for i, transicion in enumerate(nodo[1]):
                    estado_destino = transicion[1]
                    er_actual = transicion[0]
                    if len(self.separar_operador(er_actual, '|')) > 1:
                        continue

                    if len(er_actual) > 1 and er_actual.endswith('+'):
                        ER = er_actual[:-1]
                        n1, n2, trans_entrada = self.cerradura_positiva(ER, estado_destino)
                        nodo[1][i] = trans_entrada
                        grafo_ajustado.append(n1)
                        grafo_ajustado.append(n2)
                        bandera = True
                        break
                    if bandera:
                        break
                if bandera:
                    grafo_ajustado = self.aplicar_ajuste_parentesis(grafo_ajustado)
                    break
        return grafo_ajustado




    def obtener_grafo_final(self, nodos):

        while not self.es_grafo_final(nodos):
            nodos = self.aplicar_transformacion_or(nodos)
            nodos = self.obtener_grafo_desconcatenado(nodos)


            nodos = self.aplicar_kleene(nodos)
            nodos = self.aplicar_positiva(nodos)


        return nodos




# ======================================================================================================================


#================================ORQUESTADOR============================================================================

    def obtener_elementos_automata(self):
        elementos = []
        alfabeto = self.obtener_alfabeto()
        nodos = self.obtener_grafo_final(self.agregar_nodos_inicial_final())
        estados = self.obtener_conjunto_estados(nodos)
        q0 = 0
        qf = 1
        elementos.append(alfabeto)
        elementos.append(q0)
        elementos.append(qf)
        elementos.append(self.ajustar_estados(estados))
        elementos.append(self.separar_transiciones(nodos))
        return elementos


    def separar_transiciones(self, nodos):
        transiciones = []
        for nodo in nodos:
            for transicion in nodo[1]:
                origen = f"q{nodo[0]}"
                simbolo = str(transicion[0])
                destino = f"q{transicion[1]}"
                if(len(simbolo)==0):
                    simbolo = "-------"
                    destino = "-------"
                tr = f"{origen:<7} | {simbolo:^7} | {destino:<7}\n"
                transiciones.append(tr)

        return transiciones

    def ajustar_estados(self, estados):
        estados_str = []
        for estado in estados:
            est = "q"+str(estado)
            estados_str.append(est)
        return estados_str


#=======================================================================================================================


    def print_elementos_automata(self):
        elementos = self.obtener_elementos_automata()
        print("ALFABETO: ")
        print(elementos[0])
        print("=========================")
        print("ESTADO INICIAL: ")
        print(elementos[1])
        print("ESTADO FINAL: ")
        print(elementos[2])
        print("=========================")
        print("ESTADOS: ")
        print(elementos[3])
        print("=========================")
        for nodo in elementos[4]:
            print(nodo)
            print("")

        return 0



