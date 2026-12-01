# Puntos de supervisión humana


| Riesgo | P | I | Puntaje | Categoría | Punto de supervisión |
|---|---:|---:|---:|---|---|
| Inyección en informe de avance | 3 | 5 | 15 | Crítico | Revisar el documento sospechoso antes de autorizar una respuesta real. |
| Indicadores desactualizados | 3 | 4 | 12 | Alto | El PM valida la vigencia del informe antes de utilizar la recomendación. |
| Exposición de recursos o presupuesto en logs | 2 | 5 | 10 | Alto | El responsable autoriza el acceso o exportación de los registros. |
| Cambio de prompt que elimina restricciones | 2 | 4 | 8 | Medio | Aprobación de la nueva versión mediante el grafo. |
| Reasignación de recursos sin evidencia | 2 | 4 | 8 | Medio | El responsable verifica las fuentes y aprueba cualquier cambio de recursos. |

### Consideraciones
1. El grafo implementa la aprobación del cambio de prompt en memoria. 
2. El logging demuestra el descarte de documentos y la construcción del contexto, sin llamar a un modelo real.
