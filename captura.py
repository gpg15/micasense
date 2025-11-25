import requests
import time
import os
from datetime import datetime

CAMERA_IP = "192.168.1.83"
BASE = f"http://{CAMERA_IP}"

def trigger_capture():
    print("📸 Disparando captura...")
    r = requests.get(f"{BASE}/capture", timeout=5)
    r.raise_for_status()
    print("✔ Captura realizada")

def get_file_list():
    r = requests.get(f"{BASE}/file/list", timeout=5)
    r.raise_for_status()
    return r.json()["files"]  # lista de objetos con "id", "name", "timestamp", etc.

def download_file(file_id, filename):
    print(f"⬇ Descargando {filename} ...")
    r = requests.get(f"{BASE}/file?file={file_id}", timeout=10)
    r.raise_for_status()
    with open(filename, "wb") as f:
        f.write(r.content)
    print(f"✔ Guardado: {filename}")

def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = "captures"

    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    # 1) Tomar captura
    trigger_capture()

    # 2) Esperar que el filesystem de la cámara actualice (2–4 segundos)
    time.sleep(4)

    # 3) Obtener lista completa de archivos
    print("📂 Leyendo lista de archivos...")
    files = get_file_list()

    # 4) Filtrar solo los archivos recién generados (por timestamp del sistema)
    #    Nota: El archivo tiene un campo "timestamp" en segundos UNIX
    now_unix = int(time.time())
    
    recent_files = [
        f for f in files
        if abs(now_unix - int(f["timestamp"])) < 10   # archivos generados ~ahora
    ]

    print(f"📄 Archivos recientes detectados: {len(recent_files)}")

    if not recent_files:
        print("⚠ No se detectaron archivos nuevos. ¿La cámara guardó correctamente?")
        return

    # 5) Descargar cada archivo
    for f in recent_files:
        file_id = f["id"]
        ext = f["name"].split(".")[-1]
        local_name = f"{timestamp}_{file_id}.{ext}"
        local_path = os.path.join(out_dir, local_name)

        download_file(file_id, local_path)

    print("\n🎉 ¡Listo! Las imágenes están en la carpeta 'captures/'")

if __name__ == "__main__":
    main()
