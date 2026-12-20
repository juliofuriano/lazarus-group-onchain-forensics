import pandas as pd

LAZARUS_FILE = "LAZARUS_MASTER_2020_2026.zip"   # Admite .zip o .csv directamente
BINANCE_FILE = "BINANCE_HACKER_MASTER_2026.csv"
SALIDA_MATRIZ = "MATRIZ_INTERSECCION_34_DIRECCIONES_VERIFICADA.csv"
FECHA_ATAQUE = pd.Timestamp("2026-10-29T00:00:00Z")


def cruzar_entidades():
    laz = pd.read_csv(LAZARUS_FILE, low_memory=False)
    bh = pd.read_csv(BINANCE_FILE, low_memory=False)

    # Garantizar que el histórico de Lazarus no incluye filas del dataset auxiliar
    if "origen_archivo" in laz.columns:
        laz = laz[~laz["origen_archivo"].isin([
            "BINANCE_HACKER_MASTER_2026.csv",
            "MATRIZ_INTERSECCION_34_DIRECCIONES.csv"
        ])].copy()

    # Direcciones únicas en ambos conjuntos
    laz_addrs = set(laz["fromAddress"].dropna().astype(str)) | set(laz["toAddress"].dropna().astype(str))
    bh_addrs = set(bh["fromAddress"].dropna().astype(str)) | set(bh["toAddress"].dropna().astype(str))

    interseccion = sorted(laz_addrs & bh_addrs)

    # Registros cruzados en Binance Hacker (previos vs. posteriores al 29/10/2026)
    bh_match = bh[bh["fromAddress"].isin(interseccion) | bh["toAddress"].isin(interseccion)].copy()
    bh_match["dt"] = pd.to_datetime(bh_match["blockTimestamp"], utc=True)

    pre = int((bh_match["dt"] < FECHA_ATAQUE).sum())
    post = int((bh_match["dt"] >= FECHA_ATAQUE).sum())

    print("-" * 55)
    print(f"Movimientos Lazarus Group     : {len(laz):,}")
    print(f"Movimientos Binance Hacker    : {len(bh):,}")
    print(f"Direcciones únicas coincidentes: {len(interseccion)}")
    print(f"Registros cruzados (Binance)  : {len(bh_match)} ({pre} previos, {post} posteriores)")
    print("-" * 55)

    # Construir tabla resumen por dirección
    laz["dt"] = pd.to_datetime(laz["blockTimestamp"], utc=True, errors="coerce")
    filas = []
    for addr in interseccion:
        sub_l = laz[(laz["fromAddress"] == addr) | (laz["toAddress"] == addr)]
        sub_b = bh_match[(bh_match["fromAddress"] == addr) | (bh_match["toAddress"] == addr)]

        f_min = sub_l["dt"].min().strftime("%Y-%m-%d")
        f_max = sub_l["dt"].max().strftime("%Y-%m-%d")
        b_pre = int((sub_b["dt"] < FECHA_ATAQUE).sum())
        b_post = int((sub_b["dt"] >= FECHA_ATAQUE).sum())

        filas.append({
            "address": addr,
            "Apariciones_Lazarus": f"{len(sub_l)} txs ({f_min} a {f_max})",
            "Apariciones_Binance": f"{len(sub_b)} txs ({b_pre} prev, {b_post} post)",
        })

    pd.DataFrame(filas).to_csv(SALIDA_MATRIZ, index=False, encoding="utf-8-sig")
    print(f"Matriz verificada guardada en : {SALIDA_MATRIZ}")


if __name__ == "__main__":
    cruzar_entidades()