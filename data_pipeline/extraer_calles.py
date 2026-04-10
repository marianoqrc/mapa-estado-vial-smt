import osmnx as ox
import geopandas as gpd

def extraer_red_vial():
    print("Conectando a OpenStreetMap...")
    
    lugares = [
        "San Miguel de Tucumán, Tucumán, Argentina",
        "Yerba Buena, Tucumán, Argentina"
    ]
    
    print(f"Descargando datos de {lugares}...")
    # Usamos network_type='drive' para traer solo calles transitables por autos
    grafo = ox.graph_from_place(lugares, network_type='drive')
    
    print("Procesando geometrías...")
    nodos, calles = ox.graph_to_gdfs(grafo)
    
    # 1. Definimos las columnas que IDEALMENTE queremos
    columnas_deseadas = ['name', 'highway', 'surface', 'geometry']
    
    # 2. Programación defensiva: Solo seleccionamos las que REALMENTE vinieron de OSM
    columnas_existentes = [col for col in columnas_deseadas if col in calles.columns]
    calles_filtradas = calles[columnas_existentes].copy()
    
    # 3. Si 'surface' no vino, la creamos con valor 'desconocido' 
    # Esto asegura que el archivo final siempre tenga el mismo formato para el Frontend
    if 'surface' not in calles_filtradas.columns:
        print("Aviso: No se encontraron datos de 'surface', se asignará 'desconocido'.")
        calles_filtradas['surface'] = 'desconocido'
        
    # 4. Limpieza de nombres
    if 'name' in calles_filtradas.columns:
        # A veces OSM devuelve una lista de nombres para una calle, tomamos el primero
        calles_filtradas['name'] = calles_filtradas['name'].apply(lambda x: x[0] if isinstance(x, list) else x)
        calles_filtradas['name'] = calles_filtradas['name'].fillna("Sin Nombre")
    
    # 5. Exportamos el resultado
    archivo_salida = "calles_smt_yb.geojson"
    print("Exportando a GeoJSON... (Esto puede demorar unos segundos)")
    calles_filtradas.to_file(archivo_salida, driver="GeoJSON")
    print(f"¡Éxito! Archivo guardado como: {archivo_salida}")

if __name__ == "__main__":
    extraer_red_vial()