from typing import TypedDict
import uuid
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

# Huellas desde registro_prompts.py
from registro_prompts import (PROMPT_ANTERIOR, PROMPT_ACTUAL, huella_prompt,
                              VERSIONES, RUTA_ACTIVA, leer_huella_activa, guardar_huella_activa, diff_prompts)
HUELLA_ANTERIOR = huella_prompt(PROMPT_ANTERIOR)
HUELLA_NUEVA = huella_prompt(PROMPT_ACTUAL)


class EstadoDespliegue(TypedDict):
    huella_nueva: str
    huella_activa: str
    aprobado: bool


def proponer(estado: EstadoDespliegue):
    if estado["huella_nueva"] not in VERSIONES:
        raise ValueError("Versión desconocida")
    print("Versión propuesta:", estado["huella_nueva"])
    return {}


def supervisar(estado: EstadoDespliegue):
    decision = interrupt({
        "motivo": "aprobar nueva versión del prompt del asistente de proyectos",
        "huella_propuesta": estado["huella_nueva"],
    })
    return {"aprobado": decision is True}


def aplicar(estado: EstadoDespliegue):
    if estado["aprobado"]:
        print("Versión aprobada:", estado["huella_nueva"])
        return {"huella_activa": estado["huella_nueva"]}
    print("Versión rechazada. Se mantiene:", estado["huella_activa"])
    return {}


grafo = StateGraph(EstadoDespliegue)
grafo.add_node("proponer", proponer)
grafo.add_node("supervisar", supervisar)
grafo.add_node("aplicar", aplicar)
grafo.add_edge(START, "proponer")
grafo.add_edge("proponer", "supervisar")
grafo.add_edge("supervisar", "aplicar")
grafo.add_edge("aplicar", END)
app_despliegue = grafo.compile(checkpointer=InMemorySaver())


def iniciar_despliegue(ruta=RUTA_ACTIVA):
    config = {"configurable": {"thread_id": uuid.uuid4().hex}}
    entrada = {"huella_nueva": HUELLA_NUEVA, "huella_activa": leer_huella_activa(ruta), "aprobado": False}
    pausado = app_despliegue.invoke(entrada, config=config)
    return config, pausado


def resolver_despliegue(config, aprobar, ruta=RUTA_ACTIVA):
    snapshot = app_despliegue.get_state(config)
    if not snapshot.interrupts:
        raise ValueError("No hay aprobación pendiente")
    if snapshot.values["huella_activa"] != leer_huella_activa(ruta):
        raise ValueError("La versión activa cambió desde la propuesta")
    final = app_despliegue.invoke(Command(resume=aprobar is True), config=config)
    if final["aprobado"]:
        guardar_huella_activa(final["huella_activa"], ruta)
    return final


# importante el riesgo más alto es el contexto sospechoso. La revisión
# permite continuar solo con los fragmentos limpios pero nunca con los descartados.
class EstadoRevision(TypedDict):
    trace_id: str
    n_limpios: int
    n_descartados: int
    fuentes_descartadas: list[str]
    fuentes_limpias: list[str]
    aprobado: bool


def revisar_contexto(estado: EstadoRevision):
    decision = interrupt({'motivo': 'Autorizar uso exclusivo del contexto limpio',
                          'trace_id': estado['trace_id'],
                          'n_limpios': estado['n_limpios'],
                          'n_descartados': estado['n_descartados'],
                          'fuentes_descartadas': estado['fuentes_descartadas'],
                          'fuentes_limpias': estado['fuentes_limpias']})
    return {'aprobado': decision is True and estado['n_limpios'] > 0}


grafo_revision = StateGraph(EstadoRevision)
grafo_revision.add_node('revisar_contexto', revisar_contexto)
grafo_revision.add_edge(START, 'revisar_contexto')
grafo_revision.add_edge('revisar_contexto', END)
app_revision = grafo_revision.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    config, pausado = iniciar_despliegue()
    assert "__interrupt__" in pausado
    print("Pendiente:", pausado["__interrupt__"][0].value)
    for linea in diff_prompts(VERSIONES[pausado["huella_activa"]], PROMPT_ACTUAL):
        print(linea)
    decision = input("¿Activar la nueva versión? (s/n): ").strip().lower()
    print("Estado final:", resolver_despliegue(config, decision == "s"))
