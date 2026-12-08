import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Leer datos
df = pd.read_csv("mediciones_aneng_20261115_153656.csv").query("trama_valida == 1")

T_df = df[df["unidad"] == "°C"]
V_df = df[df["unidad"] == "V"]
I_df = df[df["unidad"] == "Am"]

t, T = T_df["elapsed_s"].to_numpy(), T_df["valor_numerico"].to_numpy()

V = np.round(np.interp(t, V_df["elapsed_s"], V_df["valor_numerico"]), 3)
I_mA = np.round(np.interp(t, I_df["elapsed_s"], I_df["valor_numerico"]), 1)
I = I_mA / 1000


#Calñibracion de la temp

temp_mercurio = np.array([0, 100.5])
temp_termocupla = np.array([-2, 94])

pol = np.polyfit(temp_termocupla, temp_mercurio, 1)

T_cal = np.polyval(pol, T)

print("Polinomio de calibracion:")
print(f"T_cal = {pol[0]:.6f}*T + {pol[1]:.6f}")


# Se eliminan los datos fuera de los limites

mascara = (T >= -2) & (T <= 94)

print("Registros utilizados:", np.sum(mascara))
print("Registros descartados:", len(T) - np.sum(mascara))

t = t[mascara]
T = T[mascara]
T_cal = T_cal[mascara]
V = V[mascara]
I_mA = I_mA[mascara]
I = I[mascara]


# Calculo de resistencia (igual que el original)

R = np.round(V / I, 3)

R_parasito = (0.085 + 0.090) / 0.380

R_limpia = R - R_parasito


lista = [0, 400, 800, 1200, 1600, 2000, len(T)-1]

for i in lista:
    print(T_cal[i], round(V[i], 4), round(I[i], 4), round(R_limpia[i], 4))


datos = [100.11, 100.02, 100.08]
print(np.std(datos))


# Incertidumbres instrumentales

dV = 0.005 * V + 3 * 0.001

dI = (0.012 * I_mA + 3 * 0.1) / 1000

dT_medida = 0.025 * T + 5 * 1

# Transformar la incertidumbre mediante la calibracion
dT = abs(pol[0]) * dT_medida


dR = np.sqrt(
    (dV / I)**2
    + ((dI * V) / (I**2))**2
    + (0.014)**2
)


# Se ajusta la temperatura calibrada

m, R0 = np.polyfit(T_cal, R_limpia, 1)

R_ajustada = m * T_cal + R0

# Calculo de R^2
SS_res = np.sum((R_limpia - R_ajustada)**2)

SS_tot = np.sum((R_limpia - np.mean(R_limpia))**2)

R2 = 1 - SS_res / SS_tot


# Coeficientes termicos

alpha0 = m / R0

alpha20 = m / (20*m + R0)


# Mostrar resultados

print(f"Pendiente: {m:.7f}")
print(f"Intercepto: {R0:.7f}")
print(f"R^2: {R2:.7f}")
print(f"Alpha 0: {alpha0:.7f} °C^-1")
print(f"Alpha 20: {alpha20:.7f} °C^-1")


plt.errorbar(
    T_cal,
    R_limpia,
    xerr=dT,
    yerr=dR,
    fmt="o",
    ms=2,
    alpha=0.35,
    errorevery=40,
    ecolor="gray",
    capsize=2,
    label="Datos"
)

plt.plot(
    T_cal,
    m*T_cal + R0,
    "r-",
    label=f"Ajuste: {m:.4g}T + {R0:.4g}"
)

plt.xlabel("Temperatura calibrada (°C)")
plt.ylabel("Resistencia (Ω)")

plt.grid(True, alpha=0.3)
plt.legend()

plt.savefig("Graficos Resultados.pdf")
plt.show()