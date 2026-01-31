import socket
import json

HOST = '127.0.0.1'
PORT = 65432

print(f"Iniciando cliente. Conectando a {HOST}:{PORT}...")

try:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        print("Conexión establecida. Esperando datos...")
        
        data = s.recv(16384) 
        
        if not data:
            print("No se recibieron datos del servidor.")
        else:
            lista_peliculas = json.loads(data.decode('utf-8'))
            
            print("\n" + "="*60)
            print(f"{'REPORTE DE PELÍCULAS 2023':^60}")
            print("="*60)
            
            for peli in lista_peliculas:
                print(f"Título:      {peli['titulo']}")
                print(f"Puntuación:  {peli.get('puntuacion', '-')}")
                print(f"Recaudación: {peli.get('recaudacion', '-')}")
                print(f"Póster URL:  {peli.get('poster', '-')}")
                print(f"Video URL:   {peli.get('trailer', '-')}")
                print("-" * 60)
                
    input("\nPresione Enter para finalizar.")

except ConnectionRefusedError:
    print("Error: No se pudo conectar al servidor.")
    print("Asegúrese de que main.py se está ejecutando previamente.")