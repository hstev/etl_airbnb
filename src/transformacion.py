import logging
import json
import pandas as pd


class Transformacion:
    def __init__(self, datos: dict):
        self.listings = datos["listings"]
        self.reviews = datos["reviews"]
        self.calendar = datos["calendar"]

    def limpiar_datos(self):
        logging.info("Iniciando limpieza")

        self.listings = self._drop_duplicates_seguro(self.listings)
        self.reviews = self._drop_duplicates_seguro(self.reviews)
        self.calendar = self._drop_duplicates_seguro(self.calendar)

        self.calendar["date"] = pd.to_datetime(self.calendar["date"], errors="coerce")
        self.reviews["date"] = pd.to_datetime(self.reviews["date"], errors="coerce")

        self.calendar = self.calendar.dropna(subset=["date"])

        logging.info("Limpieza completada")

    def _a_hashable(self, valor):
        if isinstance(valor, list):
            return tuple(self._a_hashable(v) for v in valor)
        if isinstance(valor, dict):
            return json.dumps(valor, sort_keys=True, ensure_ascii=True)
        if isinstance(valor, set):
            return tuple(sorted(self._a_hashable(v) for v in valor))
        return valor

    def _drop_duplicates_seguro(self, df: pd.DataFrame) -> pd.DataFrame:
        df_aux = df.copy()

        for columna in df_aux.columns:
            if df_aux[columna].dtype == "object":
                df_aux[columna] = df_aux[columna].map(self._a_hashable)

        mascara = ~df_aux.duplicated()
        return df.loc[mascara].copy()

    def transformar(self) -> pd.DataFrame:
        logging.info("Iniciando transformación")

        self.limpiar_datos()

        calendar = self.calendar.copy()

        # derivadas de fecha
        calendar["year"] = calendar["date"].dt.year
        calendar["month"] = calendar["date"].dt.month

        # categorización simple (simulada si no hay price)
        calendar["price_category"] = calendar["minimum_nights"].apply(
            lambda x: "Alta" if x >= 5 else "Baja"
        )

        # seleccionar columnas de listings
        listings_sel = self.listings[[
            "id",
            "neighbourhood_cleansed",
            "room_type",
            "number_of_reviews"
        ]].copy()

        listings_sel = listings_sel.rename(columns={
            "id": "listing_id",
            "neighbourhood_cleansed": "neighbourhood"
        })

        # join calendar + listings
        df_final = pd.merge(
            calendar,
            listings_sel,
            on="listing_id",
            how="left"
        )

        df_final = df_final[[
            "listing_id",
            "date",
            "year",
            "month",
            "available",
            "minimum_nights",
            "price_category",
            "neighbourhood",
            "room_type",
            "number_of_reviews"
        ]]

        logging.info(f"Dataset final: {df_final.shape[0]} filas")

        return df_final