# Exemple : figure et tableau riches (`quarto.figure_tabs`)

Écrit par `ppg-init`. À copier dans une page (`.qmd`) une fois les séries du cache en place ; les
valeurs ci-dessous sont factices et ne doivent pas être publiées.

## Figure avec ses données (onglets Graphique, Données, Sources)

```{python}
#| output: asis
import matplotlib.pyplot as plt
import pandas as pd
from ppg_core import quarto

df = pd.DataFrame({"Année": [2021, 2022, 2023], "Recettes (milliards)": [10.0, 11.5, 12.1]})
fig, ax = plt.subplots()
ax.plot(df["Année"], df["Recettes (milliards)"])
print(quarto.figure_tabs(fig, df, slug="recettes", caption="Recettes fiscales",
                         series_ids=("xx-recettes",)))
```

La figure est numérotée `fig-recettes` ; l'onglet Données donne un tableau à trier et à
exporter, et un CSV sourcé (provenance de la série `xx-recettes` du cache). Une série absente du
cache lève `KeyError` (« série inconnue ») : sans `series_ids`, le bloc se construit sans provenance.

## Tableau seul

```{python}
#| output: asis
print(quarto.figure_tabs(None, df, slug="recettes-table", caption="Recettes fiscales",
                         series_ids=("xx-recettes",)))
```

Le tableau est numéroté `tbl-recettes-table`. Un DataFrame est la forme à préférer : une chaîne
Markdown donne le bloc simple (sans tri, export ni provenance).
