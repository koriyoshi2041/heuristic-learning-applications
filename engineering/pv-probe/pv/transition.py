"""Retrospective SAT checks independent of forecast model."""

import numpy as np, pandas as pd
from pathlib import Path

path = Path(__file__).resolve().parent
z = np.load(path / "panels.npz")
d = z["date"]
i = d.searchsorted(np.datetime64("2018-01-01"))


def c(x):
    return z[x][i:]


ta = c("WS_Temp_Air_Outdoor_Amb")
v = c("WS_Wind_Speed_Avg")
s = c("SAT_Irradiance_POA_South")
n = c("SAT_Irradiance_POA_North")
t = c("SAT_Temp_PV_Module_10")
f = c("SAT_Temp_PV_Module_5")
g = (s + n) / 2
a = c("SAT_DC_Current_PV_String")
u = c("SAT_DC_Voltage_PV_String")
j = c("Fixed_DC_Current_PV_String")
k = c("Fixed_DC_Voltage_PV_String")
b = pd.DataFrame(
    dict(
        ta=ta,
        W=v,
        POA=g,
        S_N=s - n,
        T10=t,
        T5=f,
        T10_5=t - f,
        D10=t - ta,
        D5=f - ta,
        I=a,
        V=u,
        P=a * u,
        Gpoa=(c("Fixed_Irradiance_POA_East") + c("Fixed_Irradiance_POA_West")) / 2,
        If=j,
        Vf=k,
        Pf=j * k,
    ),
    index=pd.DatetimeIndex(d[i:]),
)
j = b.loc[
    "2020-04-02":"2020-04-03",
    ["ta", "W", "POA", "S_N", "T10", "T5", "T10_5", "D10", "D5", "I", "V", "P"],
]
j.to_csv(path.parent / "transition.csv", float_format="%.3f")
print(j.loc["2020-04-02 09:00":"2020-04-02 20:00"].iloc[::30].to_string())
print(j.diff().sort_values("T10_5").head(10))
