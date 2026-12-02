ADC_MIN = 0
ADC_MAX = 1023


class TramaInvalida(ValueError):
    """Línea recibida que no respeta el formato acordado."""


def es_encabezado(linea: str) -> bool:
    """Retorna True si la línea comienza con '#'."""
    return linea.lstrip().startswith("#")


def leer_canales(encabezado: str) -> list[str]:
    """Extrae los canales desde '# t_ms,A0,A1' -> ['A0', 'A1']."""
    limpio = encabezado.strip()
    if not es_encabezado(limpio):
        raise TramaInvalida(f"Encabezado sin '#': {encabezado!r}")
    partes = [p.strip() for p in limpio.lstrip("#").split(",") if p.strip()]
    if len(partes) < 2 or partes[0] != "t_ms":
        raise TramaInvalida(f"Encabezado inválido: {encabezado!r}")
    return partes[1:]


def parsear_linea(linea: str, n_canales: int) -> tuple[int, list[int]]:
    """Valida y decodifica 't_ms,N0,N1,...' -> (t_ms, [N0, N1, ...])."""
    limpio = linea.strip()
    if not limpio or es_encabezado(limpio):
        raise TramaInvalida(f"Línea vacía o encabezado: {linea!r}")
    campos = [c.strip() for c in limpio.split(",")]
    if len(campos) != 1 + n_canales:
        raise TramaInvalida(f"Campos esperados {1 + n_canales}, recibidos {len(campos)}")
    try:
        t_ms = int(campos[0])
        lecturas = [int(c) for c in campos[1:]]
    except ValueError as exc:
        raise TramaInvalida(f"Valor no entero en {linea!r}") from exc
    if t_ms < 0:
        raise TramaInvalida(f"Tiempo negativo: {t_ms}")
    for val in lecturas:
        if val < ADC_MIN or val > ADC_MAX:
            raise TramaInvalida(f"Lectura fuera de [0..1023]: {val}")
    return t_ms, lecturas


if __name__ == "__main__":
    assert parsear_linea("1200,512,49", 2) == (1200, [512, 49])
    assert es_encabezado("# t_ms,A0,A1") is True
    assert leer_canales("# t_ms,A0,A1") == ["A0", "A1"]
    for mala in ["1200,512", "1200,51x,49", "1200,1500,49"]:
        try:
            parsear_linea(mala, 2)
            raise AssertionError(f"Debió fallar: {mala}")
        except TramaInvalida:
            pass
    print("Pruebas de protocolo.py OK")