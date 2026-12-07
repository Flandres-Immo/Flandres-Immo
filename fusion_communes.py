import json

with open("communes_nord.json", "r", encoding="utf-8") as f:
    nord = json.load(f)

with open("communes_pas_de_calais.json", "r", encoding="utf-8") as f:
    pas_de_calais = json.load(f)

communes = {
    "type": "FeatureCollection",
    "features": nord["features"] + pas_de_calais["features"]
}

with open("data/communes_59_62.geojson", "w", encoding="utf-8") as f:
    json.dump(communes, f, ensure_ascii=False)

print("Fusion terminée !")
print("Nombre total de communes :", len(communes["features"]))