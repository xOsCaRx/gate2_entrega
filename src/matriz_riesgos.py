def puntaje_riesgo(probabilidad, impacto):
    return probabilidad * impacto

def categoria_riesgo(puntaje):
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad, impacto):
    categoria_actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    vecinos = [(probabilidad + 1, impacto), (probabilidad - 1, impacto),
               (probabilidad, impacto + 1), (probabilidad, impacto - 1)]
    for p2, i2 in vecinos:
        if not (1 <= p2 <= 5 and 1 <= i2 <= 5):
            continue
        if categoria_riesgo(puntaje_riesgo(p2, i2)) != categoria_actual:
            return True
    return False


riesgos = [
    {"riesgo": "Inyección de prompt en un informe de avance recuperado",
     "probabilidad": 3, "impacto": 5,
     "mitigacion": "Filtro de patrones, separación de roles y delimitación"},
    {"riesgo": "Exposición de datos de recursos o presupuesto en logs",
     "probabilidad": 2, "impacto": 5,
     "mitigacion": "Registrar longitud, conteos y huella de fuente, no contenido completo"},
    {"riesgo": "Recomendación basada en indicadores de avance desactualizados",
     "probabilidad": 3, "impacto": 4,
     "mitigacion": "Revisar fecha de informes y actualizar el índice antes de consultar"},
    {"riesgo": "Activación de un prompt que elimina restricciones del asistente",
     "probabilidad": 2, "impacto": 4,
     "mitigacion": "Versionado, diff y aprobación previa"},
    {"riesgo": "Recomendación de reasignación de recursos sin respaldo documental",
     "probabilidad": 2, "impacto": 4,
     "mitigacion": "Exigir citas y declarar falta de información en el prompt.Validar citas antes de usar la recomendación"},
]

if __name__ == "__main__":
    for r in riesgos:
        r["puntaje"] = puntaje_riesgo(r["probabilidad"], r["impacto"])
        r["categoria"] = categoria_riesgo(r["puntaje"])
        r["al_limite"] = esta_en_el_limite(r["probabilidad"], r["impacto"])

    for r in sorted(riesgos, key=lambda x: -x["puntaje"]):
        marca = "[AL LIMITE]" if r["al_limite"] else ""
        print(f"{r['categoria']:8} ({r['puntaje']:2}) - {r['riesgo']} {marca}")
        print("  Mitigación:", r["mitigacion"])
    assert len(riesgos) >= 5
    assert any(r["categoria"] in ("ALTO", "CRITICO") for r in riesgos)
    assert not esta_en_el_limite(1, 1)
    assert esta_en_el_limite(4, 4)
