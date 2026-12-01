# Decisión de personalización — Asistente de gestión de proyectos con IA

## 1. El problema

El asistente necesita consultar información vigente sobre avances, riesgos, bloqueos y recursos de los proyectos para recomendar acciones sustentadas en datos y fuentes identificables. Las recomendaciones deben quedar sujetas a revisión humana antes de ejecutar acciones.

## 2. Resultado del método de decisión

| Criterio | Respuesta provisional | Fundamento del proyecto |
|---|---|---|
| Información cambia seguido | True | Se propone actualizar semanalmente los estados y riesgos. |
| Problema de formato o tono | False | No se dispone de una evaluación acreditada de 20 respuestas propias que demuestre al menos 3 incumplimientos. |
| Dataset grande y de calidad | False | No se ha acreditado la disponibilidad de 200 ejemplos etiquetados propios ni la revisión de 20 al azar. |
| Presupuesto limitado o iteración rápida | True | Se propone como requisito del piloto evaluar cambios en menos de un día. Por otro lado el presupuesto para el piloto es limitado. |
| Necesita múltiples variantes | False | Se propone una sola versión de comportamiento para el piloto, por lo demás atender a múltiples usuarios no implica entrenar modelos distintos. |

- RAG: **5 puntos**.
- PEFT: **1 punto**.
- Fine-tuning completo: **0 puntos**.

**Candidata: RAG.**

Prueba de sensibilidad: al cambiar exclusivamente `informacion_cambia_seguido` a False, RAG obtiene 2 puntos, PEFT 1 y fine-tuning completo 0. RAG pierde los 3 puntos asociados a información cambiante, pero conserva la ventaja por iteración rápida.

## 3. Técnica elegida y por qué

Elijo RAG para el piloto porque el problema central es acceder a información vigente de los proyectos y fundamentar las recomendaciones con fuentes, sin tener que reentrenar el modelo cada vez que cambien los datos. PEFT y fine-tuning se reconsiderarán si la evaluación propia demuestra problemas persistentes de comportamiento o formato. RAG evita el costo inicial de etiquetado para entrenamiento y de ajuste de parámetros, aunque requiere preparación del corpus, embeddings, almacenamiento, consultas y evaluación.

## 4. Qué necesitarías para ejecutarla

Para el piloto, propongo crear e indexar 3 documentos de prueba: 

1. Un informe de avance con indicadores
2. Un registro de riesgos y bloqueos
3. Un informe de recursos. 

Con ellos, realizar consultas para comprobar que el asistente recupera información relevante y genera recomendaciones sustentadas en las fuentes.