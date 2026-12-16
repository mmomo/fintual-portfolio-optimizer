import io

import cvxpy as cp
import numpy as np
import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile

app = FastAPI(title="Portfolio optimizer")
TRADING_DAYS = 252


def load_returns(raw: bytes) -> pd.DataFrame:
    df = pd.read_csv(io.BytesIO(raw), index_col=0)
    df = df.apply(pd.to_numeric, errors="coerce").dropna(axis=1, how="all").dropna()
    if df.shape[0] < 30 or df.shape[1] < 2:
        raise ValueError("Need at least 2 assets and 30 complete rows of returns")
    if not np.isfinite(df.to_numpy()).all():
        raise ValueError("Returns must be finite numbers")
    return df


def optimize(returns: pd.DataFrame, risk_level: float, max_weight: float) -> dict[str, float]:
    n = returns.shape[1]
    if max_weight * n < 1:
        raise ValueError(f"max_weight must be at least 1/{n} for weights to sum to 1")

    mu = returns.mean().to_numpy() * TRADING_DAYS
    # S = L L^T, so ||L^T w|| is the annualized volatility
    centered = (returns - returns.mean()).to_numpy()
    factor = centered * np.sqrt(TRADING_DAYS / (len(returns) - 1))
    factor = np.linalg.qr(factor, mode="r")

    w = cp.Variable(n)
    vol = cp.norm(factor @ w, 2)
    limits = [cp.sum(w) == 1, w >= 0, w <= max_weight]

    problem = cp.Problem(cp.Maximize(mu @ w), limits + [vol <= risk_level])
    problem.solve(solver=cp.CLARABEL)
    if problem.status not in ("optimal", "optimal_inaccurate"):
        floor = cp.Problem(cp.Minimize(vol), limits).solve(solver=cp.CLARABEL)
        raise ValueError(f"Infeasible: the minimum achievable volatility is {floor:.4f}")

    weights = np.where(w.value < 1e-6, 0, w.value)
    weights = weights / weights.sum()
    return {t: round(float(x), 6) for t, x in zip(returns.columns, weights)}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/optimize-portfolio")
def optimize_portfolio(
    file: UploadFile = File(...),
    risk_level: float = Form(..., gt=0, allow_inf_nan=False),
    max_weight: float = Form(..., gt=0, le=1),
):
    try:
        returns = load_returns(file.file.read())
        return {"optimal_portfolio": optimize(returns, risk_level, max_weight)}
    except (ValueError, pd.errors.ParserError) as e:
        raise HTTPException(status_code=422, detail=str(e))
