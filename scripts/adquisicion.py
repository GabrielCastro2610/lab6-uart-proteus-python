from pathlib import Path
import argparse
import csv
import sys
import time
import numpy as np
import serial

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from libs.conversion import CONFIG_CANALES
from libs.protocolo import TramaInvalida, es_encabezado, leer_canales, parsear_linea


def leer_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Adquisición de sensores por UART")
    parser.add_argument("--puerto", required=True, help="Ej. COM7 o COM5")
    parser.add_argument("--baudios", type=int, default=9600, choices=[9600, 57600, 115200])
    parser.add_argument("--duracion", type=float, default=65.0, help="Duración en segundos")
    parser.add_argument("--salida", type=Path, default=Path("datos/medicion_proteus.csv"))
    return parser.parse_args()


def main() -> None:
    args = leer_argumentos()
    if args.duracion <= 0:
        raise SystemExit("--duracion debe ser positiva.")

    ruta_csv = args.salida if args.salida.is_absolute() else (RAIZ / args.salida)
    ruta_csv.parent.mkdir(parents=True, exist_ok=True)

    canales = ["A0", "A1"]
    validas = 0
    invalidas = 0
    tiempos_ms: list[int] = []

    print(f"Puerto {args.puerto} | {args.baudios} 8N1 | {','.join(canales)}")
    print("  t [s]  | Pot [V] |  T [C]")

    inicio = time.monotonic()
    try:
        with serial.serial_for_url(
            args.puerto,
            baudrate=args.baudios,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1.0,
        ) as ser, ruta_csv.open("w", newline="", encoding="utf-8") as f:
            if not args.puerto.startswith("socket://"):
                time.sleep(2.0)
            ser.reset_input_buffer()

            writer = csv.writer(f)
            header_escrito = False

            while (time.monotonic() - inicio) < args.duracion:
                raw = ser.readline()
                if not raw:
                    continue
                linea = raw.decode("ascii", errors="replace").strip()
                if not linea:
                    continue

                if es_encabezado(linea):
                    try:
                        canales = leer_canales(linea)
                    except TramaInvalida:
                        invalidas += 1
                    continue

                try:
                    t_ms, cuentas = parsear_linea(linea, len(canales))
                except TramaInvalida:
                    invalidas += 1
                    continue

                if not header_escrito:
                    cols_conv = [
                        f"{CONFIG_CANALES[c][0]}_{CONFIG_CANALES[c][1]}"
                        for c in canales
                        if c in CONFIG_CANALES
                    ]
                    writer.writerow(["t_ms", *canales, *cols_conv])
                    f.flush()
                    header_escrito = True

                vals_conv: list[float] = []
                for idx, ch in enumerate(canales):
                    if ch in CONFIG_CANALES:
                        _, _, fn = CONFIG_CANALES[ch]
                        vals_conv.append(round(fn(cuentas[idx]), 4))
                    else:
                        vals_conv.append(float(cuentas[idx]))

                writer.writerow([t_ms, *cuentas, *vals_conv])
                validas += 1
                tiempos_ms.append(t_ms)

                if validas % 10 == 0:
                    f.flush()

                fila_txt = " | ".join(f"{v:7.2f}" for v in vals_conv)
                print(f" {t_ms / 1000.0:6.2f}  | {fila_txt}")

    except KeyboardInterrupt:
        print("\nDetenido con Ctrl+C.")
    except serial.SerialException as exc:
        print(f"\nError de puerto serie: {exc}")

    fs_real = 0.0
    if len(tiempos_ms) >= 2:
        med_dt = float(np.median(np.diff(np.array(tiempos_ms, dtype=float))))
        if med_dt > 0:
            fs_real = 1000.0 / med_dt

    print("\n--- Resumen ---")
    print(f"CSV guardado    : {ruta_csv}")
    print(f"Líneas válidas  : {validas}")
    print(f"Líneas inválidas: {invalidas}")
    print(f"fs real         : {fs_real:.2f} Hz")


if __name__ == "__main__":
    main()