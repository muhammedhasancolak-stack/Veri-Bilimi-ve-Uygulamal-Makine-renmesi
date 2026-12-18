"""Model pipeline'ları ve ortak yardımcı fonksiyonlar.

Her model bir Pipeline içindedir:
  ön işleme (StandardScaler + OneHotEncoder) -> [PolynomialFeatures] -> regresör
ve TransformedTargetRegressor ile log1p(fiyat) üzerinde eğitilir. Tahminler
otomatik olarak tekrar USD'ye çevrilir; böylece R² ve RMSE doğrudan dolar
ölçeğinde hesaplanır.
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures, StandardScaler

from ayarlar import (TEMIZ_VERI, HEDEF, SAYISAL_OZELLIKLER, KATEGORIK_OZELLIKLER,
                     TUM_OZELLIKLER, RANDOM_STATE, TEST_ORANI)


def veri_bol():
    df = pd.read_csv(TEMIZ_VERI)
    X, y = df[TUM_OZELLIKLER], df[HEDEF]
    return train_test_split(X, y, test_size=TEST_ORANI, random_state=RANDOM_STATE)


def _on_isleme(polinom_derece: int | None = None) -> ColumnTransformer:
    sayisal_adimlar = [("olcekle", StandardScaler())]
    if polinom_derece:
        sayisal_adimlar.append(("polinom", PolynomialFeatures(degree=polinom_derece, include_bias=False)))
    return ColumnTransformer([
        ("sayisal", Pipeline(sayisal_adimlar), SAYISAL_OZELLIKLER),
        ("kategorik", OneHotEncoder(handle_unknown="ignore"), KATEGORIK_OZELLIKLER),
    ])


def _log_hedef(pipe: Pipeline) -> TransformedTargetRegressor:
    return TransformedTargetRegressor(regressor=pipe, func=np.log1p, inverse_func=np.expm1)


def dogrusal_regresyon():
    return _log_hedef(Pipeline([("on_isleme", _on_isleme()), ("model", LinearRegression())]))


def polinomsal_regresyon(derece: int = 2, model=None):
    return _log_hedef(Pipeline([("on_isleme", _on_isleme(derece)),
                                ("model", model or LinearRegression())]))


def knn_regresyon(k: int = 5):
    return _log_hedef(Pipeline([("on_isleme", _on_isleme()),
                                ("model", KNeighborsRegressor(n_neighbors=k))]))


TEMEL_MODELLER = {
    "Doğrusal Regresyon": dogrusal_regresyon,
    "Polinomsal Regresyon (derece=2)": polinomsal_regresyon,
    "KNN Regresyon (k=5)": knn_regresyon,
}


def metrikler(y_gercek, y_tahmin) -> dict:
    return {
        "R2": r2_score(y_gercek, y_tahmin),
        "RMSE": float(np.sqrt(mean_squared_error(y_gercek, y_tahmin))),
        "MAE": mean_absolute_error(y_gercek, y_tahmin),
    }
