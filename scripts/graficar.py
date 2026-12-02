from pathlib import Path
import argparse
import sys
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from libs.conversion import cuentas_a_celsius_lm35, cuentas_a_voltaje, resolucion
from libs.graficos import METADATOS_GRAFICO, graficar_sensores


def leer_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Estadísticos y gráficos desde CSV")
    parser.add_argument("--entrada", type=Path, default=Path("datos/medicion_proteus.csv"))
    parser.add_argument("--salida", type=Path, default=Path("figuras/"))
    return parser.parse_args()


def main() -> None:
    args = leer_argumentos()
    ruta_csv = args.entrada if args.entrada.is_absolute() else (RAIZ / args.entrada)
    dir_fig = args.salida if args.salida.is_absolute() else (RAIZ / args.salida)

    df = pd.read_csv(ruta_csv)
    dts_ms = np.diff(df["t_ms"].to_numpy(dtype=float))
    mediana_dt = float(np.median(dts_ms))
    fs_real = 1000.0 / mediana_dt if mediana_dt > 0 else 0.0

    print(f"Muestras válidas : {len(df)}")
    print(f"Mediana Δt       : {mediana_dt:.2f} ms | fs real: {fs_real:.2f} Hz")
    print(f"Resolución A0    : {resolucion(cuentas_a_voltaje)*1000:.3f} mV/cuenta")
    print(f"Resolución A1    : {resolucion(cuentas_a_celsius_lm35):.4f} °C/cuenta\n")

    print("Canal   |    Mín |    Máx |  Media | Desv.Est.")
    print("-" * 48)
    for col in METADATOS_GRAFICO:
        if col in df.columns:
            s = df[col]
            print(
                f"{col:7s} | {s.min():6.2f} | {s.max():6.2f} | "
                f"{s.mean():6.2f} | {s.std(ddof=1):8.3f}"
            )

    png = graficar_sensores(df, dir_fig / f"{ruta_csv.stem}_sensores.png")
    print(f"\nFigura guardada en: {png}")


if __name__ == "__main__":
    main()