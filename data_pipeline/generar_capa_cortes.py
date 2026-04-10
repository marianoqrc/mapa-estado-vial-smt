import geopandas as gpd
import pandas as pd
import json

def generar_mapa_cortes():
    print("Cargando el mapa base de calles...")
    # Cargamos el geojson gigante que extrajimos de OSM
    calles_gdf = gpd.read_file("../frontend/calles_smt_yb.geojson")
    
    # Este es el JSON limpio que logramos en el paso anterior
    cortes_detectados = [
        {
            "tipo_ubicacion": "tramo",
            "calle_principal": "Inca Garcilaso",
            "estado": "Corte Total"
        },
        {
            "tipo_ubicacion": "tramo",
            "calle_principal": "José Ingenieros",
            "estado": "Corte Total"
        },
        {
            "tipo_ubicacion": "tramo",
            "calle_principal": "Av. Mitre",
            "estado": "Corte Total"
        },
        {
            "tipo_ubicacion": "interseccion",
            "calle_1": "Marina Alfaro",
            "estado": "Corte Total"
        },
        {
            "tipo_ubicacion": "interseccion",
            "calle_1": "Av. Juan B. Justo",
            "estado": "Corte Parcial"
        }
    ]

    geometrias_afectadas = []

    print("Buscando calles afectadas...")
    for corte in cortes_detectados:
        # Tomamos el nombre de la calle a buscar
        calle_buscar = corte.get('calle_principal') or corte.get('calle_1')
        
        # Limpieza básica para mejorar el matching con OSM
        # Quitamos "Av." para que "Av. Mitre" haga match con "Avenida Mitre" o "Mitre"
        termino_busqueda = calle_buscar.replace("Av. ", "").strip()
        
        # Usamos Pandas para buscar si el nombre de la calle contiene nuestra búsqueda
        match = calles_gdf[calles_gdf['name'].str.contains(termino_busqueda, case=False, na=False)].copy()
        
        if not match.empty:
            print(f" -> ¡Match encontrado para: {calle_buscar}!")
            # Le agregamos una nueva columna con el estado (Corte Total o Parcial)
            match['estado_corte'] = corte['estado']
            geometrias_afectadas.append(match)
        else:
            print(f" -> No se encontró la calle: {calle_buscar}")

    # Si encontramos al menos una calle, unimos todo y guardamos
    if geometrias_afectadas:
        print("\nGenerando nueva capa espacial...")
        # Unimos todos los pedacitos encontrados en un solo GeoDataFrame
        cortes_gdf = gpd.GeoDataFrame(pd.concat(geometrias_afectadas, ignore_index=True))
        
        # Exportamos el archivo para nuestro Frontend
        archivo_salida = "../frontend/cortes_activos.geojson"
        cortes_gdf.to_file(archivo_salida, driver="GeoJSON")
        print(f"¡Éxito! Archivo guardado como: {archivo_salida}")
    else:
        print("No se generó el archivo porque no hubo coincidencias.")

if __name__ == "__main__":
    generar_mapa_cortes()