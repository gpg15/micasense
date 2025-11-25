import requests
import time
import os
from datetime import datetime

CAMERA_IP = "192.168.1.83"  # Cambiar si hace falta
BASE_URL = f"http://{CAMERA_IP}"

def take_capture():
    print("📸 Disparando captura...")
    r = requests.get(f"{BASE_URL}/capture", timeout=5)
    r.raise_for_status()
    print("✔ Captura realizada")
    return True

def get_image_list():
    r = requests.get(f"{BASE_URL}/images", timeout=5)
    r.raise_for_status()
    return r.json()

def download_images(images, folder, timestamp):
    if not os.path.exists(folder):
        os.makedirs(folder)

    for img in images:
        filename = f"{timestamp}_{img}"
        url = f"{BASE_URL}/images/{img}"

        print(f"⬇ Descargando {img} ...")
        r = requests.get(url, timeout=10)

        with open(os.path.join(folder, filename), "wb") as f:
            f.write(r.content)

        print(f"✔ Guardado como {filename}")

def main():
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")  # AAAAMMDD_HHMMSS
    folder = "captures"

    # 1) Capturar
    take_capture()

    # 2) Esperar que la cámara procese (~1–2 segundos)
    time.sleep(2)

    # 3) Obtener lista de imágenes disponibles
    print("📂 Obteniendo lista de imágenes...")
    imgs = get_image_list()

    print(f"Encontradas {len(imgs)} imágenes.")

    # 4) Descargar todo con timestamp
    download_images(imgs, folder, ts)

    print("\n🎉 Listo! Imágenes guardadas en la carpeta 'captures/'")

if __name__ == "__main__":
    main()
