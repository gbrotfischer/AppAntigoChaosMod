# utils.py
import os
import json
import requests
from io import BytesIO
from PIL import Image, ImageTk

BASE_DIR = os.path.dirname(__file__)
DEFAULT_GIFT_JSON = os.path.join(BASE_DIR, "data", "gifts.tiktok.json")
CACHE_DIR = os.path.join(BASE_DIR, "data", ".cache")

os.makedirs(CACHE_DIR, exist_ok=True)

def load_gift_list():
    with open(DEFAULT_GIFT_JSON, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("GiftList", [])

def fetch_gift_image(gift):
    """
    Retorna um PhotoImage (tkinter) para o gift.
    Faz cache local para não ficar baixando sempre.
    """
    uri = gift["icon"]["url_list"][0]
    filename = os.path.join(CACHE_DIR, f"{gift['id']}.webp")
    if not os.path.exists(filename):
        resp = requests.get(uri, timeout=5)
        resp.raise_for_status()
        with open(filename, "wb") as fw:
            fw.write(resp.content)
    # agora abre com PIL e converte para PhotoImage
    img = Image.open(filename).convert("RGBA")
    img = img.resize((64,64), Image.ANTIALIAS)
    return ImageTk.PhotoImage(img)
