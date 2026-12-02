from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

METADATOS_GRAFICO: dict[str, tuple[str, str, str]] = {
    "Pot_V": ("Potenciómetro (A0)", "Voltaje [V]", "tab:blue"),
    "T_C": ("Sensor LM35 (A1)", "Temperatura [°C]", "tab:red"),
}


def graficar_sensores(df: pd.DataFrame, ruta_salida: Path, dpi: int = 200) -> Path:
    """Genera un PNG con un subplot por sensor usando t_ms en segundos."""
    cols = [c for c in METADATOS_GRAFICO if c in df.columns]
    if not cols:
        raise ValueError("El CSV no tiene columnas convertidas ('Pot_V', 'T_C').")

    t_s = df["t_ms"].to_numpy(dtype=float) / 1000.0
    fig, axs = plt.subplots(len(cols), 1, sharex=True, figsize=(9.5, 3.3 * len(cols)))
    if len(cols) == 1:
        axs = [axs]

    for ax, col in zip(axs, cols):
        titulo, ylabel, color = METADATOS_GRAFICO[col]
        y = df[col].to_numpy(dtype=float)
        media = float(y.mean())

        ax.plot(t_s, y, color=color, lw=1.5, label=titulo)
        ax.axhline(media, color="dimgray", ls="--", lw=1.1, label=f"Media = {media:.2f}")
        ax.set_title(titulo, fontweight="bold")
        ax.set_ylabel(ylabel)
        ax.grid(True, ls=":", alpha=0.65)
        ax.legend(loc="upper right")

    axs[-1].set_xlabel("Tiempo del Arduino [s]")
    plt.tight_layout()
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(ruta_salida, dpi=dpi)
    plt.close(fig)
    return ruta_salida