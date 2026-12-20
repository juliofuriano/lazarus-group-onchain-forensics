# Análisis Técnico-Forense On-Chain: Lazarus Group (2020–2026) y Caso "Binance Hacker"

Repositorio con el informe completo, los conjuntos de datos depurados y los scripts de Python utilizados para auditar 76 meses de actividad *on-chain* atribuida a **Lazarus Group (DPRK)** y evaluar su convergencia operativa con el incidente **"Binance Hacker"** (octubre de 2026).

## Resumen de métricas clave

* **Periodo analizado:** 17 de agosto de 2020 – 8 de noviembre de 2026 (76 meses naturales).
* **Fuente primaria:** Arkham Intelligence (9.772 exportaciones CSV manuales de Lazarus Group + 432 exportaciones de *Top Counterparties* de Binance Hacker).
* **Dataset maestro Lazarus Group:** 119.652 movimientos únicos (94.161 hashes de transacción) tras depurar 72.319 registros (duplicados, *dusting* y *address poisoning*), abarcando 48.936 direcciones en 11 redes blockchain.
* **Volumen económico contabilizado:** 14.399,19 millones de USD (49,05 % correspondiente a movimientos internos de *layering*).
* **Dataset auxiliar Binance Hacker:** 9.595 transacciones únicas vinculadas a la entidad y sus 6 principales contrapartes operativas.
* **Resultado del cruce:** **34 direcciones únicas coincidentes** (263 registros: 159 previos al 29/10/2026 y 104 posteriores), correspondientes íntegramente a infraestructura pública o compartida (15 contratos/routers DEX, 12 *hot wallets* de CEX, 3 puentes *cross-chain*, 2 contratos de Tornado.Cash y 2 direcciones de sistema).

## Contenido del repositorio

| Archivo | Descripción |
| :--- | :--- |
| `Informe Técnico-Forense Lazarus Group.pdf` | Informe completo (versión revisada) con cronología 2020–2026, arquitectura de blanqueo en 3 capas, matriz de 34 direcciones y conclusiones periciales. |
| `MATRIZ_INTERSECCION_34_DIRECCIONES.csv` | Tabla auditable con las 34 direcciones coincidentes, etiquetas de Arkham, categoría e historial en ambos datasets. |
| `LAZARUS_MASTER_2020_2026.zip` | Dataset maestro depurado de Lazarus Group (119.652 movimientos únicos). |
| `BINANCE_HACKER_MASTER_2026.csv` | Dataset auxiliar depurado de Binance Hacker y sus *Top Counterparties* (9.595 movimientos únicos). |
| `01_limpieza_depuracion.py` | Script de Python para unificar exportaciones brutas de Arkham, eliminar duplicados y ordenar cronológicamente el dataset maestro. |
| `02_cruce_entidades.py` | Script reproducible que cruza ambos datasets y verifica las 34 direcciones coincidentes y los 263 registros. |

## Cómo reproducir el cruce

Requisitos: Python 3 y `pandas` (`pip install pandas`).

```bash
python 02_cruce_entidades.py
