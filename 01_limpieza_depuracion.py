import os
import zipfile
import io
import pandas as pd

# Carpeta con las exportaciones brutas de Arkham (CSVs o ZIPs)
RUTA_BASE = "./raw_data"
ARCHIVO_SALIDA = "LAZARUS_MASTER_2020_2026.csv"
ARCHIVOS_EXCLUIDOS = {
    ARCHIVO_SALIDA,
    "BINANCE_HACKER_MASTER_2026.csv",
    "MATRIZ_INTERSECCION_34_DIRECCIONES.csv",
}


def consolidar_arkham(ruta_base):
    lista_dfs = []
    archivos_leidos = 0

    for raiz, _, archivos in os.walk(ruta_base):
        for archivo in archivos:
            if archivo in ARCHIVOS_EXCLUIDOS:
                continue

            ruta_completa = os.path.join(raiz, archivo)

            # 1. Leer archivos CSV sueltos en carpetas y subcarpetas
            if archivo.lower().endswith(".csv"):
                try:
                    df = pd.read_csv(ruta_completa, low_memory=False)
                    df["origen_archivo"] = os.path.relpath(ruta_completa, ruta_base)
                    lista_dfs.append(df)
                    archivos_leidos += 1
                except Exception as e:
                    print(f"[!] Error leyendo CSV {ruta_completa}: {e}")

            # 2. Leer archivos CSV dentro de cualquier .zip (sin descomprimir en disco)
            elif archivo.lower().endswith(".zip"):
                try:
                    with zipfile.ZipFile(ruta_completa, "r") as z:
                        for nombre_interno in z.namelist():
                            if nombre_interno.lower().endswith(".csv") and not nombre_interno.startswith("__MACOSX"):
                                try:
                                    with z.open(nombre_interno) as f:
                                        df = pd.read_csv(io.BytesIO(f.read()), low_memory=False)
                                        df["origen_archivo"] = f"{archivo}/{nombre_interno}"
                                        lista_dfs.append(df)
                                        archivos_leidos += 1
                                except Exception as e:
                                    print(f"[!] Error en {nombre_interno} dentro de {archivo}: {e}")
                except Exception as e:
                    print(f"[!] Error abriendo ZIP {ruta_completa}: {e}")

    if not lista_dfs:
        print("No se encontraron archivos CSV en la ruta especificada.")
        return

    print(f"Archivos CSV procesados: {archivos_leidos}")

    df_total = pd.concat(lista_dfs, ignore_index=True)
    filas_brutas = len(df_total)

    # Eliminar duplicados exactos por solapamiento de exportaciones
    columnas_clave = [
        col for col in [
            "transactionHash", "blockTimestamp", "fromAddress",
            "toAddress", "tokenAddress", "unitValue", "tokenId", "chain"
        ] if col in df_total.columns
    ]
    df_limpio = df_total.drop_duplicates(subset=columnas_clave, keep="first").copy()
    filas_unicas = len(df_limpio)

    # Ordenar cronológicamente (2020 -> 2026)
    if "blockTimestamp" in df_limpio.columns:
        df_limpio["dt_temp"] = pd.to_datetime(df_limpio["blockTimestamp"], errors="coerce")
        df_limpio = df_limpio.sort_values(by="dt_temp", ascending=True).drop(columns=["dt_temp"])

    df_limpio.to_csv(ARCHIVO_SALIDA, index=False, encoding="utf-8-sig")

    print("-" * 55)
    print(f"Filas totales antes de limpiar : {filas_brutas:,}")
    print(f"Filas duplicadas eliminadas    : {filas_brutas - filas_unicas:,}")
    print(f"Transacciones únicas finales   : {filas_unicas:,}")
    if "historicalUSD" in df_limpio.columns:
        volumen_usd = pd.to_numeric(df_limpio["historicalUSD"], errors="coerce").sum()
        print(f"Volumen total acumulado (USD)  : ${volumen_usd:,.2f}")
    print(f"Archivo guardado en            : {ARCHIVO_SALIDA}")
    print("-" * 55)


if __name__ == "__main__":
    consolidar_arkham(RUTA_BASE)