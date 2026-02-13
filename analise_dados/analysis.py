import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("dataset.csv")#carrega o dataset

print("\n=== Dataset ===")
print(df)

print("\n=== Estatísticas ===")
print(df.describe())

print("\n=== Time com mais gols ===")
print(df.loc[df["goals"].idxmax()])

print("\n=== Média de precisão ===")
print(df["accuracy"].mean())


plt.figure()# gera o grafico 
plt.bar(df["team"], df["goals"])
plt.title("Goals per Team")
plt.xlabel("Team")
plt.ylabel("Goals")

plt.savefig("plot.png")
print("\nGráfico salvo como plot.png")