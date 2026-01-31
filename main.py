import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import json
import socket

# --- CONFIGURACIÓN DEL PROYECTO ---
OMDB_API_KEY = "6d9d5aa8"
HOST = '127.0.0.1'
PORT = 65432

def obtener_peliculas_wikipedia():
    """Obtiene una lista de películas recientes desde Wikipedia."""
    print("[1/4] Accediendo a Wikipedia...")
    url = "https://en.wikipedia.org/wiki/List_of_American_films_of_2023"
    movies = []
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Extracción de tablas de películas
        tables = soup.find_all("table", class_="wikitable")
        for table in tables:
            rows = table.find_all("tr")[1:]
            for row in rows:
                cols = row.find_all("td")
                if cols and len(cols) > 1:
                    title = cols[0].get_text(strip=True)
                    movies.append(title)
                    if len(movies) >= 5: break
            if len(movies) >= 5: break
            
    except Exception as e:
        print(f"Error en scraping estático: {e}")

    # Lista por defecto en caso de fallo de conexión o bloqueo
    if not movies:
        print("Aviso: No se obtuvieron datos. Utilizando lista local.")
        movies = ["Barbie", "Oppenheimer", "Guardians of the Galaxy Vol. 3", "The Super Mario Bros. Movie", "John Wick: Chapter 4"]
    
    return movies

def obtener_datos_api(titulo):
    """Consulta la API de OMDb para obtener metadatos."""
    print(f"[2/4] Consultando API para: {titulo}")
    try:
        url = f"http://www.omdbapi.com/?t={titulo}&apikey={OMDB_API_KEY}"
        res = requests.get(url)
        data = res.json()
        
        if data.get("Response") == "True":
            return {
                "titulo": data.get("Title"),
                "recaudacion": data.get("BoxOffice", "N/A"),
                "puntuacion": data.get("imdbRating", "N/A"),
                "poster": data.get("Poster", "N/A")
            }
    except Exception as e:
        print(f"Error en API Rest: {e}")
    return None

def obtener_trailer_selenium(titulo):
    """Busca el enlace del tráiler oficial en YouTube usando Selenium."""
    print(f"[3/4] Buscando tráiler para: {titulo}")
    trailer_url = "No encontrado"
    
    try:
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        options.add_argument('--log-level=3')
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        
        driver.get(f"https://www.youtube.com/results?search_query={titulo}+trailer+official")
        time.sleep(2)
        
        video = driver.find_element(By.ID, "video-title")
        if video:
            trailer_url = video.get_attribute("href")
            
        driver.quit()
    except Exception as e:
        print(f"Error en Selenium: {e}")
        
    return trailer_url

def main():
    print("Iniciando proceso de extracción de datos...")
    peliculas = obtener_peliculas_wikipedia()
    datos_finales = []

    for peli in peliculas:
        info = obtener_datos_api(peli)
        
        if info:
            # Filtrado de datos: Se descartan películas con puntuación baja o inválida
            try:
                nota = float(info["puntuacion"])
                if nota > 5.0:
                    info["trailer"] = obtener_trailer_selenium(peli)
                    datos_finales.append(info)
                else:
                    print(f"Descartado por filtrado (Score <= 5.0): {peli}")
            except:
                # Inclusión por defecto si la nota no es numérica
                info["trailer"] = obtener_trailer_selenium(peli)
                datos_finales.append(info)

    # Transmisión de datos vía Socket
    print("\n[4/4] Iniciando servidor de sockets...")
    print(f"Escuchando en {HOST}:{PORT}")
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        conn, addr = s.accept()
        with conn:
            print(f"Conexión establecida con {addr}")
            mensaje_json = json.dumps(datos_finales)
            conn.sendall(mensaje_json.encode('utf-8'))
            print("Datos transmitidos correctamente.")

if __name__ == "__main__":
    main()