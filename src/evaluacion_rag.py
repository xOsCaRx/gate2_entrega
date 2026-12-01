import json
import sys
from rag_indexer import RAIZ, cargar_vectorstore, indexar_corpus, buscar_similares

CASOS = [('¿Cuál es el gap de avance?', {'avance.txt'}), ('¿Qué bloquea la integración?', {'riesgos.txt'}), ('¿Cuánto presupuesto se ha consumido?', {'presupuesto.txt'})]

def calcular_precision_cobertura_f1(recuperados, esperados):
    aciertos = len(recuperados & esperados)
    precision = aciertos / len(recuperados) if recuperados else 0
    recall = aciertos / len(esperados) if esperados else 0
    f1 = 2*precision*recall/(precision+recall) if precision+recall else 0
    return precision, recall, f1

def evaluar(simulado=True):
    vs = cargar_vectorstore(simulado=simulado)
    indexar_corpus(vs)
    filas = []
    for pregunta, esperados in CASOS:
        recuperados = {d.metadata['fuente'] for d in buscar_similares(vs,pregunta,k=2)}
        p,r,f = calcular_precision_cobertura_f1(recuperados,esperados)
        filas.append({'pregunta':pregunta,'esperados':sorted(esperados),'recuperados':sorted(recuperados),'precision':p,'recall':r,'f1':f})
    resultado = {'simulado':simulado,'alcance':'Prueba con embeddings no semánticos' if simulado else 'Evaluación de recuperación semántica sobre corpus piloto','k':2,'casos':filas,'promedios':{m:sum(f[m] for f in filas)/len(filas) for m in ('precision','recall','f1')}}
    (RAIZ / ('metricas_simuladas.json' if simulado else 'metricas_reales.json')).write_text(json.dumps(resultado,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(resultado,ensure_ascii=False,indent=2))
    return resultado

if __name__ == '__main__':
    evaluar('--real' not in sys.argv)
