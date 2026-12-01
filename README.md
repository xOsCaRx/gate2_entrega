# Asistente de gestión de proyectos con IA — Gate 2

## Instalación (macOS)

Al ser un proyecto nuevo exclusivo para la entrega del core 2. Asegura la instalación como sigue:
desde la raíz del proyecto, con Python 3.10 o superior (preferentemente 3.11/3.12 por compatibilidad):

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Ejecución sin API

```bash
python src/rag_indexer.py
python src/servicio_rag.py
python src/ensayo_gate2.py
python src/evaluacion_rag.py
python src/registro_prompts.py
python src/grafo_supervision.py
python src/matriz_riesgos.py
pytest tests/test_gate2.py -v
python src/rubrica_gate2.py
```

Al ejecutar 'servicio_rag' preguntar por ejemplo: ¿Cuál es el gap de avance?. El modelo simulado devuelve un extracto del primer documento recuperado y su cita. No acredita calidad de respuesta ni búsqueda semántica. Los tokens son de prueba y el costo de API es cero. La latencia se mide al ejecutar. Para el grafo responder 's' en la primera solicitud y 'n' en la segunda. La activación de prompt se demuestra en el estado del grafo, no modifica archivos. 

## Ejecución con Gemini

1. Copiar '.env.example' a '.env', completar la clave, verificar los identificadores de modelos disponibles y las tarifas vigentes por millón de tokens. 
2. El identificador de generación es el usado anteriormente en las pruebas locales, no se ha comprobado su disponibilidad actual.

```bash
cp .env.example .env
# editar .env antes de continuar
python src/rag_indexer.py --real
python src/servicio_rag.py --real
python src/evaluacion_rag.py --real
```

1. Los índices de prueba y real se guardan por separado. 
2. Al editar, añadir o retirar un TXT en 'corpus/', la siguiente ejecución agrega solo los chunks nuevos y elimina los obsoletos. 
3. Los fragmentos sin cambios conservan sus IDs. No borrar los índices entre corridas.
4. Si se requiere cambiar el modelo de embeddings, crea un índice separado o reconstruye el correspondiente deliberadamente. No se incluyen índices generados ni credenciales en Git.

## Evidencia

'rag_logs.jsonl' contiene eventos, trace_id, huella del prompt, tokens, latencia de recuperación/armado/generación y costo estimado de generación (no incluye embeddings, null si faltan tarifas o tokens). No almacena preguntas, respuestas ni documentos completos. La latencia total registrada suma las tres etapas medidas, no incluye revisión humana ni indexación. `metricas_simuladas.json` y `metricas_reales.json` se generan al evaluar tres preguntas con k=2, relevancia a nivel de fuente y promedios macro. Las pruebas automáticas usan el modo simulado. Las citas comprueban referencias válidas, no garantizan por sí solas la exactitud semántica.

Si todos los documentos son sospechosos no se invoca el modelo. Si hay una mezcla, se requiere aprobación humana antes de usar solo los limpios, sin aprobación se abstiene. El punto de supervisión usa memoria del proceso. Los controles de acceso a logs y vigencia de informes se documentan, no se automatizan.

1. 'docs/decision_personalizacion.md': Define qué técnica se usará: RAG, PEFT 1 0 fine-tuning completo
2. 'docs/supervision_riesgos.md': Contiene la matriz de riesgos observados.
3. 'docs/registro_ensayo.md': Registra las métricas obtenidas de costo, lantencia, tokens de una ejecución real.


## Pasos sugeridos para ejecución


| Orden | Comando | Propósito |
|---:|---|---|
| 1 | `python3 src/rag_indexer.py` | Indexar el corpus. |
| 2 | `python3 src/rag_indexer.py` | Comprobar la reutilización del índice ya persistido. |
| 3 | `pytest tests/test_gate2.py -v` | Verificar los criterios no compensables. |
| 4 | `python3 src/ensayo_gate2.py` | Ejecutar el ensayo funcional integrado. |
| 5 | `python3 src/servicio_rag.py` | Realizar una consulta simulada. |
| 6 | `python3 src/evaluacion_rag.py` | Generar métricas simuladas de recuperación. |
| 7 | `python3 src/logging_rag.py` | Verificar el logging y el filtro de inyección. |
| 8 | `python3 src/registro_prompts.py` | Comprobar el versionado de prompts. |
| 9 | `python3 src/grafo_supervision.py` | Probar el rechazo de una versión del prompt (responder 'n'). |
| 10 | `python3 src/grafo_supervision.py` | Probar la aprobación de una versión del prompt (responder 's'). |
| 11 | `python3 src/matriz_riesgos.py` | Verificar la matriz de riesgos. |
| 12 | `python3 src/rag_indexer.py --real` | Indexar el corpus con Gemini. |
| 13 | `python3 src/evaluacion_rag.py --real` | Generar métricas reales de Precision, Recall y F1. |
| 14 | `python3 src/servicio_rag.py --real` | Realizar una consulta real y registrar consumo, costo y latencia. |
| 15 | `python3 -m pytest -v` | Ejecutar todas las pruebas automáticas. |
| 16 | `python3 src/rubrica_gate2.py` | Realizar la autoevaluación ponderada del Gate 2. |

**Consideraciones:**

- Todos los comandos se ejecutan desde la raíz del proyecto.
- El entorno virtual debe estar activo.
- Los pasos 12 a 14 requieren acceso a la API de Gemini.
- Los pasos 9 y 10 se ejecutan en el mismo proyecto.