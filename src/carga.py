import logging
import math
import sqlite3
from pathlib import Path

import pandas as pd


class Carga:
    """Gestiona la carga de datos transformados a SQLite y archivos XLSX.

    Incluye verificaciones para asegurar que la cantidad de registros cargados
    coincide con la esperada.
    """

    EXCEL_MAX_ROWS = 1_048_575

    def __init__(self):
        """Prepara directorio de salida y ruta de base de datos SQLite."""

        self.output_dir = Path("data")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.db_path = self.output_dir / "airbnb.db"

    def cargar_sqlite(self, df: pd.DataFrame, tabla: str = "airbnb") -> bool:
        """Inserta el DataFrame en SQLite y verifica la cantidad de registros."""

        registros_esperados = len(df)
        logging.info(
            "Cargando a SQLite en tabla '%s' con %s registros esperados",
            tabla,
            registros_esperados,
        )

        if df.empty:
            logging.warning("El DataFrame de entrada está vacío; se cargará una tabla sin registros")

        with sqlite3.connect(self.db_path) as conn:
            df.to_sql(tabla, conn, if_exists="replace", index=False)

        cargado_ok = self.verificar_carga_sqlite(registros_esperados, tabla)
        if not cargado_ok:
            logging.error("Verificación SQLite fallida para la tabla '%s'", tabla)
        else:
            logging.info("Datos cargados correctamente en SQLite")

        return cargado_ok

    def verificar_carga_sqlite(self, registros_esperados: int, tabla: str = "airbnb") -> bool:
        """Valida que la tabla SQLite tenga la misma cantidad de registros esperada."""

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
            registros_cargados = cursor.fetchone()[0]

        coincide = registros_cargados == registros_esperados
        if coincide:
            logging.info(
                "Verificación SQLite exitosa | tabla=%s, esperados=%s, cargados=%s",
                tabla,
                registros_esperados,
                registros_cargados,
            )
        else:
            logging.error(
                "Verificación SQLite fallida | tabla=%s, esperados=%s, cargados=%s",
                tabla,
                registros_esperados,
                registros_cargados,
            )

        return coincide

    def exportar_excel(self, df: pd.DataFrame, nombre_base: str = "airbnb") -> list[Path]:
        """Exporta el DataFrame a XLSX o CSV según volumen.
        
        Para datasets < 5M: exporta a uno o varios XLSX.
        Para datasets >= 5M: exporta a CSV (rápido) + XLSX con resumen (primeras 100k filas).
        """

        total_registros = len(df)
        logging.info("Exportando %s registros", total_registros)

        if total_registros == 0:
            ruta_vacia = self.output_dir / f"{nombre_base}.xlsx"
            df.to_excel(ruta_vacia, index=False)
            logging.warning("Se generó XLSX vacío: %s", ruta_vacia)
            return [ruta_vacia]

        # Para datasets muy grandes, usar CSV + XLSX resumen
        if total_registros >= 5_000_000:
            logging.info("Dataset muy grande (%s registros). Exportando a CSV + XLSX resumen", total_registros)
            ruta_csv = self.output_dir / f"{nombre_base}.csv"
            df.to_csv(ruta_csv, index=False, encoding="utf-8-sig")
            logging.info("Archivo CSV generado: %s", ruta_csv)

            # Exportar XLSX con resumen (primeras 100k registros)
            df_resumen = df.head(100_000)
            ruta_xlsx_resumen = self.output_dir / f"{nombre_base}_preview.xlsx"
            df_resumen.to_excel(ruta_xlsx_resumen, index=False)
            logging.info("XLSX preview generado: %s (primeras 100k registros)", ruta_xlsx_resumen)

            return [ruta_csv, ruta_xlsx_resumen]

        # Para datasets medianos, particionarlos en varios XLSX
        total_partes = max(1, math.ceil(total_registros / self.EXCEL_MAX_ROWS))
        rutas_generadas: list[Path] = []

        for parte in range(total_partes):
            inicio = parte * self.EXCEL_MAX_ROWS
            fin = min((parte + 1) * self.EXCEL_MAX_ROWS, total_registros)
            df_parte = df.iloc[inicio:fin]

            if total_partes == 1:
                ruta = self.output_dir / f"{nombre_base}.xlsx"
            else:
                ruta = self.output_dir / f"{nombre_base}_parte_{parte + 1:02d}.xlsx"

            df_parte.to_excel(ruta, index=False)
            rutas_generadas.append(ruta)

            logging.info(
                "Archivo XLSX generado: %s (filas %s a %s)",
                ruta,
                inicio,
                fin - 1,
            )

        return rutas_generadas

    def verificar_exportacion_excel(self, rutas: list[Path], registros_esperados: int) -> bool:
        """Verifica existencia y conteo de registros en XLSX/CSV exportados.
        
        Lógica:
        - Si hay CSV: verifica que CSV contenga todos los registros (es la fuente de verdad).
        - Si hay solo XLSX: suma todos los archivos XLSX.
        - Si hay CSV + XLSX preview: ignora el preview, verifica solo CSV.
        """

        if not rutas:
            logging.error("No se generaron archivos para verificar")
            return False

        # Separar archivos CSV y XLSX
        archivos_csv = [r for r in rutas if r.suffix.lower() == ".csv"]
        archivos_xlsx = [r for r in rutas if r.suffix.lower() == ".xlsx"]

        # Si hay CSV, la fuente de verdad es el CSV (que es completo)
        if archivos_csv:
            csv_ruta = archivos_csv[0]
            if not csv_ruta.exists():
                logging.error("Archivo CSV no encontrado: %s", csv_ruta)
                return False

            filas_csv = len(pd.read_csv(csv_ruta))
            coincide = filas_csv == registros_esperados
            
            if coincide:
                logging.info(
                    "Verificación CSV exitosa (fuente de verdad) | esperados=%s, csv=%s",
                    registros_esperados,
                    filas_csv,
                )
            else:
                logging.error(
                    "Verificación CSV fallida | esperados=%s, csv=%s",
                    registros_esperados,
                    filas_csv,
                )

            # Log informativo del XLSX de preview si existe
            if archivos_xlsx:
                for xlsx_ruta in archivos_xlsx:
                    if xlsx_ruta.exists():
                        filas_xlsx = len(pd.read_excel(xlsx_ruta))
                        logging.info("XLSX preview presente (no cuenta en verificación): %s (%s filas)", xlsx_ruta.name, filas_xlsx)

            return coincide

        # Si solo hay XLSX (sin CSV), sumar todas las particiones
        total_exportado = 0
        for xlsx_ruta in archivos_xlsx:
            if not xlsx_ruta.exists():
                logging.error("Archivo XLSX no encontrado: %s", xlsx_ruta)
                return False

            filas_archivo = len(pd.read_excel(xlsx_ruta))
            total_exportado += filas_archivo
            logging.info("Verificación XLSX | %s: %s filas", xlsx_ruta.name, filas_archivo)

        coincide = total_exportado == registros_esperados
        if coincide:
            logging.info(
                "Verificación XLSX exitosa | esperados=%s, exportados=%s",
                registros_esperados,
                total_exportado,
            )
        else:
            logging.error(
                "Verificación XLSX fallida | esperados=%s, exportados=%s",
                registros_esperados,
                total_exportado,
            )

        return coincide

    def ejecutar(self, df: pd.DataFrame):
        """Orquesta la carga completa y valida la integridad del resultado."""

        registros_esperados = len(df)

        sqlite_ok = self.cargar_sqlite(df, tabla="airbnb")
        rutas_excel = self.exportar_excel(df, nombre_base="airbnb")
        excel_ok = self.verificar_exportacion_excel(rutas_excel, registros_esperados)

        if sqlite_ok and excel_ok:
            logging.info("Proceso de carga completado y validado correctamente")
            return

        raise ValueError("La carga finalizó con inconsistencias. Revisar logs para más detalles.")