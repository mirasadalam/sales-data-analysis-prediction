"""Fixed-origin annual forecasts from calendar information only."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score


def calendar(index):
    # January is the reference month. Fixed origin keeps train and future aligned.
    x = pd.DataFrame(index=index)
    x["trend"] = 12 * (index.year - 2015) + index.month - 1
    for m in range(2, 13):
        x[f"month_{m}"] = (index.month == m).astype(int)
    return x


def predict(history):
    """Predict all 12 months at once. No observed future month enters the fit."""
    if len(history) < 24 or history.index[-1].month != 12:
        raise ValueError("Need two full years ending in December")
    future = pd.date_range(history.index[-1] + pd.offsets.MonthBegin(), periods=12, freq="MS")
    x = calendar(history.index)
    out = pd.DataFrame(index=future)
    train_mae = {}
    for label, model in [("Linear", LinearRegression()), ("Ridge", Ridge(alpha=1.0))]:
        model.fit(x, history)
        out[label] = model.predict(calendar(future))
        train_mae[label] = mean_absolute_error(history, model.predict(x))
    out["Last year"] = history.iloc[-12:].to_numpy()
    return out, train_mae


def evaluate(history, actual):
    out, train_mae = predict(history)
    if not out.index.equals(actual.index):
        raise ValueError("Expected the next 12 months in order")
    rows = {}
    for label, values in out.items():
        rows[label] = {"MAE": mean_absolute_error(actual, values),
                       "RMSE": root_mean_squared_error(actual, values),
                       "R2": r2_score(actual, values),
                       "Fit MAE": train_mae.get(label, np.nan)}
    return out.assign(Actual=actual), pd.DataFrame(rows).T

