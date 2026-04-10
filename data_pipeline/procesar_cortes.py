import re
import json

def analizar_tuits(texto_tuits):
    cortes_detectados = []
    
    # Hemos creado una variable con los caracteres válidos para calles en Argentina 
    # (letras, números, espacios, puntos para 'Av.' y, muy importante: tildes y eñes)
    caracteres_calle = r"[a-zA-ZáéíóúÁÉÍÓÚñÑ0-9\s\.]+"
    
    # Procesamos línea por línea para evitar que se mezclen los tuits
    lineas = texto_tuits.split('\n')
    
    for linea in lineas:
        # Limpiamos espacios en blanco a los costados
        linea = linea.strip()
        if not linea:
            continue
            
        # Armamos los patrones inyectando nuestros caracteres válidos
        # El .*? significa "ignorá cualquier cosa (como 'ambas trochas') hasta que diga 'corte'"
        patron_entre = rf"({caracteres_calle}) entre ({caracteres_calle}) y ({caracteres_calle}).*?corte (total|parcial)"
        patron_interseccion = rf"({caracteres_calle}) y ({caracteres_calle}).*?corte (total|parcial)"
        
        # 1. Buscamos primero si es un corte de TRAMO (Entre dos calles)
        match_entre = re.search(patron_entre, linea, re.IGNORECASE)
        if match_entre:
            cortes_detectados.append({
                "tipo_ubicacion": "tramo",
                "calle_principal": match_entre.group(1).strip(" ."), # .strip(" .") borra puntos molestos
                "desde": match_entre.group(2).strip(" ."),
                "hasta": match_entre.group(3).strip(" ."),
                "estado": "Corte " + match_entre.group(4).capitalize()
            })
            continue # Si ya lo encontró, pasamos a la siguiente línea para que no se pise
            
        # 2. Si no es un tramo, buscamos si es una INTERSECCIÓN (Esquina)
        match_int = re.search(patron_interseccion, linea, re.IGNORECASE)
        if match_int:
            cortes_detectados.append({
                "tipo_ubicacion": "interseccion",
                "calle_1": match_int.group(1).strip(" ."),
                "calle_2": match_int.group(2).strip(" ."),
                "estado": "Corte " + match_int.group(3).capitalize()
            })

    return cortes_detectados

if __name__ == "__main__":
    texto_prueba = """
    Inca Garcilaso entre Vicente Gallo y Gerónimo Helguera (corte total, desde las 8h).
    José Ingenieros entre Av. Brígido Terán y Av. Papa Francisco (ambas trochas – corte total, desde las 8h). 
    Av. Mitre entre San Juan y Santiago (tramo este – corte total, desde las 8h).
    Wilde al 400 y 500 (corte total, desde las 8h).
    Marina Alfaro y La Plata (corte total, desde las 8h).
    Av. Juan B. Justo y acceso al Cementerio del Norte (trocha este - corte parcial).
    """
    
    resultados = analizar_tuits(texto_prueba)
    print(json.dumps(resultados, indent=4, ensure_ascii=False))