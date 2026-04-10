import geopandas as gpd
import pandas as pd
from shapely.geometry import MultiPoint
import warnings
import re

warnings.filterwarnings('ignore')

def limpiar_y_aplicar_alias(nombre):
    """Normaliza nombres y aplica alias para que coincidan con OSM"""
    if not nombre: return ""
    
    # Limpieza básica
    n = nombre.replace("Av. ", "").replace("Pje. ", "").replace("Calle ", "").strip()
    
    # DICCIONARIO DE ALIAS (Acá podés agregar más a futuro)
    alias = {
        r"Roca": "Roca|Kirchner",
        r"Alberdi": "Alberdi|Colombres",
        r"Diagonal Chaco": "Chaco",
        r"Pío XII": "Pío XII|Pio 12|Pio XII",
        r"Pedro Miguel Aráoz": "Aráoz|Araoz",
        r"Wilde": "Wilde"
    }
    
    for clave, valor in alias.items():
        if re.search(clave, n, re.IGNORECASE):
            return valor # Devuelve la expresión regular de búsqueda
            
    return n # Si no tiene alias, devuelve el nombre limpio

def filtrar_trocha(gdf_recortado, direccion):
    if gdf_recortado.empty or not direccion: return gdf_recortado
    gdf_exp = gdf_recortado.explode(index_parts=False).copy()
    if len(gdf_exp) <= 1: return gdf_exp
    
    centroides = gdf_exp.geometry.centroid
    mediana_x, mediana_y = centroides.x.median(), centroides.y.median()
    
    dir_low = direccion.lower()
    if dir_low == 'este': return gdf_exp[centroides.x > mediana_x]
    elif dir_low == 'oeste': return gdf_exp[centroides.x < mediana_x]
    elif dir_low == 'norte': return gdf_exp[centroides.y > mediana_y]
    elif dir_low == 'sur': return gdf_exp[centroides.y < mediana_y]
    return gdf_exp

def generar_mapa_cortes_preciso():
    print("Cargando el mapa base de calles...")
    calles_gdf = gpd.read_file("../frontend/calles_smt_yb.geojson")
    
    # JSON ACTUALIZADO CON TUS RELEVAMIENTOS
    cortes_detectados = [
        # TRAMOS
        {"tipo_ubicacion": "tramo", "calle_principal": "Inca Garcilaso", "desde": "Vicente Gallo", "hasta": "Gerónimo Helguera", "estado": "Corte Total", "trocha": None},
        {"tipo_ubicacion": "tramo", "calle_principal": "José Ingenieros", "desde": "Av. Brígido Terán", "hasta": "Av. Papa Francisco", "estado": "Corte Total", "trocha": None},
        {"tipo_ubicacion": "tramo", "calle_principal": "Av. Mitre", "desde": "San Juan", "hasta": "Santiago", "estado": "Corte Total", "trocha": "este"},
        {"tipo_ubicacion": "tramo", "calle_principal": "Pío XII", "desde": "Pedro Miguel Aráoz", "hasta": "Roberto Koch", "estado": "Corte Total", "trocha": None},
        {"tipo_ubicacion": "tramo", "calle_principal": "Av. Roca", "desde": "Coronel Zelaya", "hasta": "Constitución", "estado": "Corte Total", "trocha": "norte"},
        {"tipo_ubicacion": "tramo", "calle_principal": "Diagonal Chaco", "desde": "Martín Berho", "hasta": "Nicaragua", "estado": "Corte Total", "trocha": None},
        {"tipo_ubicacion": "tramo", "calle_principal": "Mariano Moreno", "desde": "Granaderos de San Martín", "hasta": "Benigno Vallejos", "estado": "Corte Parcial", "trocha": None},
        # PREVENTIVOS (Horarios en el estado para mostrar en el tooltip)
        {"tipo_ubicacion": "tramo", "calle_principal": "Lavalle", "desde": "Alberdi", "hasta": "La Rioja", "estado": "Corte Preventivo (7h a 11h)", "trocha": None},
        
        # INTERSECCIONES
        {"tipo_ubicacion": "interseccion", "calle_1": "Marina Alfaro", "calle_2": "La Plata", "estado": "Corte Total", "trocha": None},
        {"tipo_ubicacion": "interseccion", "calle_1": "Av. Juan B. Justo", "calle_2": "Cementerio", "estado": "Corte Parcial", "trocha": "este"},
        {"tipo_ubicacion": "interseccion", "calle_1": "Av. Francisco de Aguirre", "calle_2": "Rivadavia", "estado": "Corte Parcial", "trocha": "norte"},
        {"tipo_ubicacion": "interseccion", "calle_1": "Av. Francisco de Aguirre", "calle_2": "Ejército del Norte", "estado": "Corte Parcial", "trocha": "norte"},
        {"tipo_ubicacion": "interseccion", "calle_1": "Av. Francisco de Aguirre", "calle_2": "Alberdi", "estado": "Corte Parcial", "trocha": None}, # Norte y sur
        {"tipo_ubicacion": "interseccion", "calle_1": "Av. América", "calle_2": "Italia", "estado": "Corte Parcial", "trocha": "oeste"},
        {"tipo_ubicacion": "interseccion", "calle_1": "Independencia", "calle_2": "Alberdi", "estado": "Corte Parcial", "trocha": "norte"}
    ]

    geometrias_finales = []
    
    for corte in cortes_detectados:
        try:
            if corte['tipo_ubicacion'] == 'tramo':
                c_prin = limpiar_y_aplicar_alias(corte['calle_principal'])
                c_desde = limpiar_y_aplicar_alias(corte['desde'])
                c_hasta = limpiar_y_aplicar_alias(corte['hasta'])
                trocha = corte.get('trocha')
                
                print(f" -> Tramo: {c_prin} ({trocha or 'ambas manos'})")
                
                # regex=True permite usar nuestro diccionario de alias ("Roca|Kirchner")
                gdf_prin = calles_gdf[calles_gdf['name'].str.contains(c_prin, case=False, na=False, regex=True)]
                gdf_desde = calles_gdf[calles_gdf['name'].str.contains(c_desde, case=False, na=False, regex=True)]
                gdf_hasta = calles_gdf[calles_gdf['name'].str.contains(c_hasta, case=False, na=False, regex=True)]
                
                if not gdf_prin.empty and not gdf_desde.empty and not gdf_hasta.empty:
                    punto_a = gdf_prin.unary_union.intersection(gdf_desde.unary_union)
                    punto_b = gdf_prin.unary_union.intersection(gdf_hasta.unary_union)
                    
                    if not punto_a.is_empty and not punto_b.is_empty:
                        caja = punto_a.union(punto_b).envelope.buffer(0.00001)
                        tramo_recortado = gpd.clip(gdf_prin, caja).copy()
                        tramo_filtrado = filtrar_trocha(tramo_recortado, trocha)
                        tramo_filtrado['estado_corte'] = corte['estado']
                        geometrias_finales.append(tramo_filtrado)
                        print("    [EXITO]")

            elif corte['tipo_ubicacion'] == 'interseccion':
                c1 = limpiar_y_aplicar_alias(corte['calle_1'])
                c2 = limpiar_y_aplicar_alias(corte['calle_2'])
                trocha = corte.get('trocha')
                print(f" -> Intersección: {c1} y {c2}")
                
                gdf_c1 = calles_gdf[calles_gdf['name'].str.contains(c1, case=False, na=False, regex=True)]
                gdf_c2 = calles_gdf[calles_gdf['name'].str.contains(c2, case=False, na=False, regex=True)]
                
                if not gdf_c1.empty and not gdf_c2.empty:
                    # Buscamos dónde chocan las dos calles
                    cruce = gdf_c1.unary_union.intersection(gdf_c2.unary_union)
                    if not cruce.is_empty:
                        # Dibujamos un buffer de ~20 metros alrededor de la esquina
                        area_cruce = cruce.buffer(0.0002)
                        
                        # Recortamos la avenida principal usando ese circulito
                        esquina_recortada = gpd.clip(gdf_c1, area_cruce).copy()
                        esquina_filtrada = filtrar_trocha(esquina_recortada, trocha)
                        
                        esquina_filtrada['estado_corte'] = corte['estado']
                        geometrias_finales.append(esquina_filtrada)
                        print("    [EXITO]")
                        
        except Exception as e:
            print(f"    [ERROR] {e}")

    if geometrias_finales:
        cortes_precisos_gdf = gpd.GeoDataFrame(pd.concat(geometrias_finales, ignore_index=True))
        cortes_precisos_gdf.to_file("../frontend/cortes_activos.geojson", driver="GeoJSON")
        print(f"\n¡Éxito! Archivo guardado.")

if __name__ == "__main__":
    generar_mapa_cortes_preciso()