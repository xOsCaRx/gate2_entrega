import time
import re
from contextlib import contextmanager

@contextmanager
def medir(tiempos, etapa):
    inicio = time.perf_counter()
    try:
        yield
    finally:
        tiempos[etapa] = round((time.perf_counter() - inicio)*1000, 2)

def calcular_costo(tokens_entrada, tokens_salida, tarifa_entrada_x1M, tarifa_salida_x1M):
    return round((tokens_entrada*tarifa_entrada_x1M + tokens_salida*tarifa_salida_x1M)/1000000, 6)


def validar_citas(texto, citas):
    """Devuelve las fuentes realmente citadas, no todas las recuperadas."""
    numeros = [int(n) for n in re.findall(r'\[(\d+)\]', texto)]
    if not numeros or any(n not in citas for n in numeros):
        return []
    return list(dict.fromkeys(citas[n] for n in numeros))
