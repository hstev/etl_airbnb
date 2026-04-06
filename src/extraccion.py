import logging
from pymongo import MongoClient
import pandas as pd


class Extraccion:
    def __init__(self, db_name="airbnb_taller2", uri="mongodb://localhost:27017/"):
        self.client = MongoClient(uri)
        self.db = self.client[db_name]
        logging.info(f"Conectado a MongoDB: {db_name}")

    def obtener_coleccion(self, nombre_coleccion: str) -> pd.DataFrame:
        coleccion = self.db[nombre_coleccion]
        datos = list(coleccion.find())

        df = pd.DataFrame(datos)

        if "_id" in df.columns:
            df = df.drop(columns=["_id"])

        logging.info(f"Colección {nombre_coleccion}: {df.shape[0]} registros")
        return df

    def extraer_todos(self) -> dict:
        return {
            "listings": self.obtener_coleccion("listings"),
            "reviews": self.obtener_coleccion("reviews"),
            "calendar": self.obtener_coleccion("calendar"),
        }