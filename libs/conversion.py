from typing import Callable

VREF = 5.0
ADC_MAX = 1023
LM35_V_POR_C = 0.01


def cuentas_a_voltaje(n: int) -> float:
    """Convierte cuentas ADC (0..1023) a voltaje [V]: V = n * (5.0 / 1023)."""
    return float(n) * (VREF / ADC_MAX)


def voltaje_a_celsius_lm35(v: float) -> float:
    """Convierte voltaje [V] de LM35 (10 mV/°C) a temperatura [°C]."""
    return float(v) / LM35_V_POR_C


def cuentas_a_celsius_lm35(n: int) -> float:
    """Convierte cuentas ADC directamente a temperatura LM35 [°C]."""
    return voltaje_a_celsius_lm35(cuentas_a_voltaje(n))


def resolucion(funcion_conversion: Callable[[int], float]) -> float:
    """Unidades físicas correspondientes a 1 cuenta del ADC."""
    return abs(funcion_conversion(1) - funcion_conversion(0))


CONFIG_CANALES: dict[str, tuple[str, str, Callable[[int], float]]] = {
    "A0": ("Pot", "V", cuentas_a_voltaje),
    "A1": ("T", "C", cuentas_a_celsius_lm35),
}