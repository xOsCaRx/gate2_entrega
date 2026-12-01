pesos = {'pipeline_funcional': .25, 'recuperacion_citacion': .15, 'costo_latencia': .10, 'personalizacion': .15, 'observabilidad': .15, 'seguridad_gobernanza': .20}
def promedio_ponderado(puntajes, pesos):
    return sum(puntajes[d]*pesos[d] for d in pesos)

def evaluar_gate(puntajes, no_compensables_ok, umbral=80):
    promedio = promedio_ponderado(puntajes,pesos)
    return promedio, promedio >= umbral and no_compensables_ok

if __name__ == '__main__':
    puntajes = {d:float(input(f'{d} (0-100): ')) for d in pesos}

    criterios = ['pipeline','citas','logs sin contenido crudo','supervisión humana']
    comprobados = [input(f'{c} verificado (s/n): ').lower()=='s' for c in criterios]
    print('Promedio y aprobación:', evaluar_gate(puntajes, all(comprobados)))
