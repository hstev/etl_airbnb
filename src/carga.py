import logging
import sqlite3
from pathlib import Path


class Carga:
    EXCEL_MAX_ROWS = 1_048_576

    def __init__(self):
        self.output_dir = Path("data")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.db_path = self.output_dir / "airbnb.db"

    def cargar_sqlite(self, df):
        logging.info("Cargando a SQLite")

        conn = sqlite3.connect(self.db_path)
        df.to_sql("airbnb", conn, if_exists="replace", index=False)
        conn.close()

        logging.info("Datos cargados en SQLite")

    def exportar_excel(self, df):
        logging.info("Exportando a Excel")

        if len(df) > self.EXCEL_MAX_ROWS:
            ruta_csv = self.output_dir / "airbnb.csv"
            df.to_csv(ruta_csv, index=False)
            logging.warning(
                "Dataset demasiado grande para Excel (%s filas). Exportado como CSV: %s",
                len(df),
                ruta_csv
            )
            return

        ruta = self.output_dir / "airbnb.xlsx"
        df.to_excel(ruta, index=False)

        logging.info(f"Archivo Excel generado: {ruta}")

    def ejecutar(self, df):
        self.cargar_sqlite(df)
        self.exportar_excel(df)