import logging
from datetime import datetime
from pathlib import Path

from src.extraccion import Extraccion
from src.transformacion import Transformacion
from src.carga import Carga


def configurar_logs():
    Path("logs").mkdir(exist_ok=True)

    nombre_log = f"logs/log_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"

    logging.basicConfig(
        filename=nombre_log,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )


def main():
    configurar_logs()

    ext = Extraccion()
    datos = ext.extraer_todos()

    trans = Transformacion(datos)
    df_final = trans.transformar()

    carga = Carga()
    carga.ejecutar(df_final)

    logging.info("ETL completado correctamente")


if __name__ == "__main__":
    main()