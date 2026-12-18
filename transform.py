
from pathlib import Path
import pandas as pd

# ==========================================
# CONFIGURACION DE RUTAS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

RUTA_ORIGEN = BASE_DIR / "data" / "raw" / "online_retail_raw.csv"
RUTA_DESTINOSSS = BASE_DIRSS / "data" / "processed"

RUTA_DESTINO.mkdir(parents=True, exist_ok=True)


def transformar_datos():

    print("\n===== INICIO DE TRANSFORMACION =====")

    # 1. VERIFICAR ARCHIVO DE ENTRADA
    if not RUTA_ORIGEN.exists():
        raise FileNotFoundError(
            f"No se encontro el archivo: {RUTA_ORIGEN}"
        )

    # 2. EXTRAER DATOS
    #df = pd.read_excel(RUTA_ORIGEN) --> PARA ANTES DE PASAR A JENKINS
    df = pd.read_csv(
        RUTA_ORIGEN,
        dtype={"InvoiceNo": str, "StockCode": str},
        parse_dates=["InvoiceDate"],
        low_memory=False
    )

    registros_originales = len(df)

    print(f"Registros originales: {registros_originales}")

    # 3. ELIMINAR DUPLICADOS
    duplicados = df.duplicated().sum()
    df = df.drop_duplicates().copy()

    print(f"Duplicados eliminados: {duplicados}")

    # 4. LIMPIAR DESCRIPCIONES
    df["Description"] = df["Description"].fillna(
        "DESCRIPCION NO DISPONIBLE"
    )

    # 5. TRATAR IDENTIFICADORES DE CLIENTES
    # Se conservan los clientes desconocidos como valores nulos.

    # 6. CREAR IMPORTE DE CADA OPERACION
    df["TotalAmount"] = df["Quantity"] * df["UnitPrice"]

    # 7. CLASIFICAR REGISTROS
    precio_negativo = df["UnitPrice"] < 0

    factura_cancelada = (
        df["InvoiceNo"].astype(str).str.startswith("C")
    )

    devolucion = df["Quantity"] < 0

    # Prioridad de clasificación:
    # 1. Precio negativo
    # 2. Factura cancelada
    # 3. Devolución
    # 4. Venta

    incidencias = df[precio_negativo].copy()

    cancelaciones = df[
        ~precio_negativo & factura_cancelada
    ].copy()

    devoluciones = df[
        ~precio_negativo
        & ~factura_cancelada
        & devolucion
    ].copy()

    ventas = df[
        ~precio_negativo
        & ~factura_cancelada
        & ~devolucion
    ].copy()

    
    # 8. AGREGAR CLASIFICACION

    ventas["TipoOperacion"] = "VENTA"
    devoluciones["TipoOperacion"] = "DEVOLUCION"
    cancelaciones["TipoOperacion"] = "CANCELACION"

    # Clasificar incidencias según su descripción
    incidencias["TipoOperacion"] = "PRECIO_NEGATIVO"

    ajuste_contable = incidencias["Description"].str.contains(
      "adjust bad debt",
      case=False,
      na=False
    )

    incidencias.loc[
    ajuste_contable,
    "TipoOperacion"
    ] = "AJUSTE_CONTABLE"


    # 9. GUARDAR ARCHIVOS PROCESADOS
    ventas.to_csv(
        RUTA_DESTINO / "ventas_procesadas.csv",
        index=False,
        encoding="utf-8-sig"
    )

    devoluciones.to_csv(
        RUTA_DESTINO / "devoluciones.csv",
        index=False,
        encoding="utf-8-sig"
    )

    cancelaciones.to_csv(
        RUTA_DESTINO / "cancelaciones.csv",
        index=False,
        encoding="utf-8-sig"
    )

    incidencias.to_csv(
        RUTA_DESTINO / "incidencias.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # 10. RESUMEN DEL PROCESAMIENTO
    print("\n===== RESULTADOS DE TRANSFORMACION =====")

    print(f"Registros originales: {registros_originales}")
    print(f"Duplicados eliminados: {duplicados}")
    print(f"Registros restantes: {len(df)}")

    print(f"Ventas: {len(ventas)}")
    print(f"Devoluciones: {len(devoluciones)}")
    print(f"Cancelaciones: {len(cancelaciones)}")
    print(f"Incidencias: {len(incidencias)}")

    total_clasificado = (
        len(ventas)
        + len(devoluciones)
        + len(cancelaciones)
        + len(incidencias)
    )

    print(f"Total clasificado: {total_clasificado}")

    print("\n===== ARCHIVOS GENERADOS =====")
    print(f"Directorio: {RUTA_DESTINO}")

    print("\nTRANSFORMACION FINALIZADA CORRECTAMENTE")


if __name__ == "__main__":
    transformar_datos()
