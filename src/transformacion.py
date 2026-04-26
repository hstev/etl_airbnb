import logging
import json
import pandas as pd
from pandas.api.types import is_object_dtype


class Transformacion:
    """Aplica reglas de limpieza y transformación para datasets de Airbnb.

    Esta clase centraliza el proceso de:
    - limpieza de nulos y duplicados,
    - normalización de precios,
    - estandarización y enriquecimiento de fechas,
    - expansión de campos anidados,
    - generación de DataFrames listos para la carga final.
    """

    COLUMNAS_PRECIO = (
        "price",
        "adjusted_price",
        "weekly_price",
        "monthly_price",
        "cleaning_fee",
        "security_deposit",
        "extra_people",
    )

    def __init__(self, datos: dict):
        """Inicializa la transformación con los tres DataFrames de entrada."""

        self.listings = datos["listings"]
        self.reviews = datos["reviews"]
        self.calendar = datos["calendar"]

        self.dataframes_limpios = {}

    def _registrar_estado(self, nombre_df: str, antes: int, despues: int, etapa: str):
        """Registra en logs el impacto de una etapa de transformación."""

        eliminados = antes - despues
        logging.info(
            "%s | %s: %s -> %s (eliminados=%s)",
            etapa,
            nombre_df,
            antes,
            despues,
            eliminados,
        )

    def _a_hashable(self, valor):
        """Convierte estructuras complejas a formatos hashables para deduplicar."""

        if isinstance(valor, list):
            return tuple(self._a_hashable(v) for v in valor)
        if isinstance(valor, dict):
            return json.dumps(valor, sort_keys=True, ensure_ascii=True)
        if isinstance(valor, set):
            return tuple(sorted(self._a_hashable(v) for v in valor))
        return valor

    def _drop_duplicates_seguro(self, df: pd.DataFrame) -> pd.DataFrame:
        """Elimina duplicados incluso cuando hay columnas con listas o diccionarios."""

        df_aux = df.copy()

        for columna in df_aux.columns:
            if df_aux[columna].dtype == "object":
                df_aux[columna] = df_aux[columna].map(self._a_hashable)

        mascara = ~df_aux.duplicated()
        return df.loc[mascara].copy()

    def _limpiar_nulos_y_duplicados(self, df: pd.DataFrame, nombre_df: str) -> pd.DataFrame:
        """Limpia filas totalmente nulas y duplicadas de forma segura."""

        antes = len(df)
        logging.info("Iniciando limpieza de %s con %s registros", nombre_df, antes)

        df_limpio = df.dropna(how="all").copy()
        if len(df_limpio) < antes:
            logging.info(
                "Limpieza nulos | %s: filas totalmente nulas eliminadas=%s",
                nombre_df,
                antes - len(df_limpio),
            )

        previo_duplicados = len(df_limpio)
        df_limpio = self._drop_duplicates_seguro(df_limpio)

        self._registrar_estado(nombre_df, antes, len(df_limpio), "Limpieza")
        logging.info(
            "Limpieza duplicados | %s: duplicados eliminados=%s",
            nombre_df,
            previo_duplicados - len(df_limpio),
        )

        return df_limpio

    def _normalizar_precios(self, df: pd.DataFrame, nombre_df: str) -> pd.DataFrame:
        """Normaliza columnas de precio removiendo símbolos y convirtiendo a numérico."""

        columnas_presentes = [col for col in self.COLUMNAS_PRECIO if col in df.columns]
        if not columnas_presentes:
            logging.warning("%s no contiene columnas de precio para normalizar", nombre_df)
            return df

        for columna in columnas_presentes:
            originales_no_nulos = df[columna].notna().sum()
            serie_limpia = (
                df[columna]
                .astype(str)
                .str.replace(r"[^\d\.-]", "", regex=True)
                .replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
            )
            df[columna] = pd.to_numeric(serie_limpia, errors="coerce")

            convertidos_no_nulos = df[columna].notna().sum()
            logging.info(
                "Normalización precio | %s.%s: no_nulos_antes=%s, no_nulos_despues=%s",
                nombre_df,
                columna,
                originales_no_nulos,
                convertidos_no_nulos,
            )

        return df

    def _convertir_fechas(self, df: pd.DataFrame, nombre_df: str) -> pd.DataFrame:
        """Convierte columnas de fecha a datetime y luego a formato YYYY-MM-DD."""

        columnas_fecha = []
        for col in df.columns:
            col_lower = col.lower()
            es_columna_fecha = (
                col_lower == "date"
                or col_lower.startswith("date_")
                or col_lower.endswith("_date")
                or col_lower.endswith("_since")
            )
            if es_columna_fecha:
                columnas_fecha.append(col)

        if not columnas_fecha:
            logging.warning("%s no contiene columnas de fecha detectables", nombre_df)
            return df

        for columna in columnas_fecha:
            no_nulos_antes = df[columna].notna().sum()
            df[columna] = pd.to_datetime(df[columna], errors="coerce")
            no_nulos_despues = df[columna].notna().sum()

            if no_nulos_despues < no_nulos_antes:
                logging.warning(
                    "Conversión fecha | %s.%s: %s valores no convertidos",
                    nombre_df,
                    columna,
                    no_nulos_antes - no_nulos_despues,
                )

            df[columna] = df[columna].dt.strftime("%Y-%m-%d")
            logging.info("Conversión fecha | %s.%s estandarizada a YYYY-MM-DD", nombre_df, columna)

        return df

    def _derivar_variables_fecha(self, df: pd.DataFrame, nombre_df: str, columna_fecha: str = "date") -> pd.DataFrame:
        """Crea año, mes, día y trimestre a partir de una columna de fecha."""

        if columna_fecha not in df.columns:
            logging.warning("No se deriva fecha en %s: falta columna %s", nombre_df, columna_fecha)
            return df

        fecha_dt = pd.to_datetime(df[columna_fecha], errors="coerce")
        df["year"] = fecha_dt.dt.year
        df["month"] = fecha_dt.dt.month
        df["day"] = fecha_dt.dt.day
        df["quarter"] = fecha_dt.dt.quarter

        logging.info("Variables derivadas creadas para %s: year, month, day, quarter", nombre_df)
        return df

    def _categorizar_precios(self, df: pd.DataFrame, nombre_df: str, columna_precio: str = "price") -> pd.DataFrame:
        """Categoriza precios en rangos para facilitar el análisis descriptivo."""

        if columna_precio not in df.columns:
            logging.warning("No se categorizan precios en %s: falta columna %s", nombre_df, columna_precio)
            return df

        bins = [-0.01, 100, 200, 350, float("inf")]
        labels = ["economico", "estandar", "premium", "lujo"]
        df["price_category"] = pd.cut(df[columna_precio], bins=bins, labels=labels)

        logging.info("Categorías de precio aplicadas en %s usando %s", nombre_df, columna_precio)
        return df

    def _expandir_campos_anidados(self, df: pd.DataFrame, nombre_df: str) -> pd.DataFrame:
        """Expande columnas con diccionarios y estandariza listas cuando aplica."""

        if df.empty:
            return df

        resultado = df.copy()
        columnas_objeto = [col for col in resultado.columns if is_object_dtype(resultado[col])]

        for columna in columnas_objeto:
            serie_no_nula = resultado[columna].dropna()
            if serie_no_nula.empty:
                continue

            muestra = serie_no_nula.iloc[0]

            if isinstance(muestra, dict):
                expandido = pd.json_normalize(resultado[columna]).add_prefix(f"{columna}_")
                expandido.index = resultado.index
                resultado = pd.concat([resultado.drop(columns=[columna]), expandido], axis=1)
                logging.info("Campo anidado expandido en %s: %s", nombre_df, columna)

            elif isinstance(muestra, list):
                # Se estandariza la lista en texto JSON para mantener trazabilidad y exportación consistente.
                resultado[columna] = resultado[columna].apply(
                    lambda x: json.dumps(x, ensure_ascii=True) if isinstance(x, list) else x
                )
                logging.info("Campo lista estandarizado en %s: %s", nombre_df, columna)

        return resultado

    def limpiar_datos(self):
        """Ejecuta la limpieza base y transformaciones por cada DataFrame fuente."""

        logging.info("Iniciando limpieza y normalización de datasets")

        self.listings = self._limpiar_nulos_y_duplicados(self.listings, "listings")
        self.reviews = self._limpiar_nulos_y_duplicados(self.reviews, "reviews")
        self.calendar = self._limpiar_nulos_y_duplicados(self.calendar, "calendar")

        self.listings = self._expandir_campos_anidados(self.listings, "listings")
        self.reviews = self._expandir_campos_anidados(self.reviews, "reviews")
        self.calendar = self._expandir_campos_anidados(self.calendar, "calendar")

        self.listings = self._normalizar_precios(self.listings, "listings")
        self.calendar = self._normalizar_precios(self.calendar, "calendar")

        self.listings = self._convertir_fechas(self.listings, "listings")
        self.reviews = self._convertir_fechas(self.reviews, "reviews")
        self.calendar = self._convertir_fechas(self.calendar, "calendar")

        self.calendar = self._derivar_variables_fecha(self.calendar, "calendar", "date")
        self.calendar = self._categorizar_precios(self.calendar, "calendar", "price")
        self.listings = self._categorizar_precios(self.listings, "listings", "price")

        self.dataframes_limpios = {
            "listings": self.listings.copy(),
            "reviews": self.reviews.copy(),
            "calendar": self.calendar.copy(),
        }

        logging.info("Limpieza y normalización completadas")

    def transformar(self) -> pd.DataFrame:
        """Genera el DataFrame final listo para la capa de carga."""

        logging.info("Iniciando transformación")

        self.limpiar_datos()

        calendar = self.calendar.copy()
        reviews = self.reviews.copy()

        if "listing_id" in reviews.columns:
            reviews_agg = (
                reviews.groupby("listing_id", dropna=True)
                .agg(
                    reviews_count=("listing_id", "size"),
                    reviewers_unique=("reviewer_id", "nunique") if "reviewer_id" in reviews.columns else ("listing_id", "size"),
                )
                .reset_index()
            )
        else:
            reviews_agg = pd.DataFrame(columns=["listing_id", "reviews_count", "reviewers_unique"])
            logging.warning("No se pudo agregar reviews por listing_id: columna faltante")

        columnas_listings_base = [
            "id",
            "neighbourhood_cleansed",
            "room_type",
            "number_of_reviews",
            "price",
            "price_category",
        ]
        columnas_listings_presentes = [c for c in columnas_listings_base if c in self.listings.columns]
        listings_sel = self.listings[columnas_listings_presentes].copy()

        if "id" in listings_sel.columns:
            listings_sel = listings_sel.rename(columns={"id": "listing_id"})
        if "neighbourhood_cleansed" in listings_sel.columns:
            listings_sel = listings_sel.rename(columns={"neighbourhood_cleansed": "neighbourhood"})
        if "price" in listings_sel.columns:
            listings_sel = listings_sel.rename(columns={"price": "listing_price"})
        if "price_category" in listings_sel.columns:
            listings_sel = listings_sel.rename(columns={"price_category": "listing_price_category"})

        df_final = pd.merge(
            calendar,
            listings_sel,
            on="listing_id",
            how="left"
        )

        df_final = pd.merge(df_final, reviews_agg, on="listing_id", how="left")

        if "price" in df_final.columns and "listing_price" in df_final.columns:
            df_final["price"] = df_final["price"].fillna(df_final["listing_price"])
        elif "price" not in df_final.columns and "listing_price" in df_final.columns:
            df_final = df_final.rename(columns={"listing_price": "price"})

        if "price_category" in df_final.columns and "listing_price_category" in df_final.columns:
            df_final["price_category"] = df_final["price_category"].fillna(df_final["listing_price_category"])
        elif "price_category" not in df_final.columns and "listing_price_category" in df_final.columns:
            df_final = df_final.rename(columns={"listing_price_category": "price_category"})

        self._categorizar_precios(df_final, "df_final", "price")

        columnas_salida = [
            "listing_id",
            "date",
            "year",
            "month",
            "day",
            "quarter",
            "available",
            "minimum_nights",
            "price",
            "price_category",
            "neighbourhood",
            "room_type",
            "number_of_reviews",
            "reviews_count",
            "reviewers_unique",
        ]
        columnas_salida_presentes = [c for c in columnas_salida if c in df_final.columns]
        df_final = df_final[columnas_salida_presentes]

        if "date" in df_final.columns:
            antes_fecha = len(df_final)
            df_final = df_final.dropna(subset=["date"]).copy()
            self._registrar_estado("df_final", antes_fecha, len(df_final), "Filtro fecha")

        logging.info(f"Dataset final: {df_final.shape[0]} filas")

        return df_final

    def obtener_dataframes_limpios(self) -> dict:
        """Retorna los DataFrames intermedios listos para carga o análisis."""

        if not self.dataframes_limpios:
            logging.warning("Los DataFrames limpios aún no fueron generados; ejecutando limpiar_datos()")
            self.limpiar_datos()

        return self.dataframes_limpios.copy()