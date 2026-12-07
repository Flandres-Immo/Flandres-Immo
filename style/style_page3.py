import pandas as pd
COULEURS_RENDEMENT = {
    "06": "#E76F51",
    "13": "#F4A261",
    "31": "#E9C46A",
    "33": "#2A9D8F",
    "34": "#264653",
    "35": "#8E44AD",
    "44": "#3498DB",
    "59": "#E63946",
    "62": "#457B9D",
    "69": "#6A4C93",
    "75": "#FFB703"
}

def styliser_top100(df):
    return (
        df.style
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", "#17365D"),
                    ("color", "white"),
                    ("font-weight", "bold"),
                    ("text-align", "center"),
                    ("padding", "10px")
                ]
            },
            {
                "selector": "td",
                "props": [
                    ("padding", "8px"),
                    ("text-align", "center"),
                    ("border-bottom", "1px solid #D9E2F3")
                ]
            },
            {
                "selector": "tbody tr:nth-child(even)",
                "props": [("background-color", "#EAF1F8")]
            },
            {
                "selector": "tbody tr:nth-child(odd)",
                "props": [("background-color", "#FFFFFF")]
            }
        ])
        .map(
            lambda valeur: (
                "background-color: #D9EAD3; "
                "color: #274E13; font-weight: bold"
            ),
            subset=["Rendement (%)"]
        )
        .format({
            "Prix moyen (€/m²)": "{:.2f} €",
            "Loyer moyen (€/m²)": "{:.2f} €",
            "Rendement (%)": "{:.2f} %"
        })
    )