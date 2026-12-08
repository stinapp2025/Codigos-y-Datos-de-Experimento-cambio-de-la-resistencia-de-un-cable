import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
df = pd.read_csv("mediciones_aneng_20261115_153656.csv").query("trama_valida == 1")

T_df = df[df["unidad"] == "°C"]
V_df = df[df["unidad"] == "V"]
I_df = df[df["unidad"] == "Am"]

t, T = T_df["elapsed_s"].to_numpy(), T_df["valor_numerico"].to_numpy()

temp_termocupla = [-2.0,94]
temp_mercurio= [0,100.5]

pol = np.polyfit(temp_termocupla,temp_mercurio,1)
#Esto es un ejemplo
print(pol)

temp_cobre = np.array([T])
plt.plot(temp_termocupla,temp_mercurio,'o')
xx = np.linspace(temp_termocupla[0]-5,temp_termocupla[1]+5,100)
t_real = pol[0]*xx +pol[1]
t_cobre_real = pol[0]*temp_cobre*[1]
print(t_cobre_real)
plt.plot(xx,t_real)
plt.show()