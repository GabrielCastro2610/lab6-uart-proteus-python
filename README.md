# Laboratorio 6 / Tarea 2 — Adquisición UART y Análisis de Sensores Analógicos

Proyecto de adquisición de datos por puerto serie (`9600 8N1`), validación de tramas, conversión física (ADC de 10 bits, $V_{\text{ref}} = 5.0\text{ V}$ y sensor LM35) y generación de gráficos a partir de una simulación en Proteus.

## Estructura del repositorio

- `arduino/`: sketch y archivos compilados (`.ino` / `.hex`) para lectura analógica por UART.
- `libs/`: módulos reutilizables (`protocolo.py`, `conversion.py`, `graficos.py`).
- `scripts/`: scripts de línea de comandos (`adquisicion.py`, `graficar.py`).
- `datos/`: registros capturados en formato CSV (`medicion_proteus.csv`).
- `figuras/`: gráficos generados (`medicion_proteus_sensores.png`).
- `informe/`: informe técnico en formato IEEE (`informe_ieee_tarea2.tex` / `.pdf`).

## Requisitos y entorno

Activar el entorno `hcpi12` con `pyserial`, `numpy`, `pandas` y `matplotlib` instalados, y mantener activo el par de puertos serie virtuales (por ejemplo, `COM5` en Proteus y `COM7` en Python).

## Ejecución

1. Con la simulación en marcha en Proteus (`COMPIM` a `9600` baudios, `8N1`), capturar datos durante `65 s`:

```cmd
python scripts\adquisicion.py --puerto COM7 --baudios 9600 --duracion 65 --salida datos\medicion_proteus.csv