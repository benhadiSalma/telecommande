#!/usr/bin/env python3
"""Télécommande PC <-> iPhone en Wi-Fi local. Windows, Python 3.9+, aucune dépendance."""
import ctypes, hmac, json, secrets, socket, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import musique

PORT = 3000
# Codes des touches multimédias Windows
TOUCHES = {"playpause": 0xB3, "suivant": 0xB0, "precedent": 0xB1,
           "volplus": 0xAF, "volmoins": 0xAE, "muet": 0xAD}

fichier_cle = Path(__file__).with_name("cle.txt")
if not fichier_cle.exists():
    fichier_cle.write_text(secrets.token_hex(4))
CLE = fichier_cle.read_text().strip()

cond = threading.Condition()
attente = None          # (commande, heure) destinée à l'iPhone
ecouteur = 0            # numéro de la dernière requête d'écoute
dernier_passage = 0.0


def touche(code):
    ctypes.windll.user32.keybd_event(code, 0, 1, 0)  # appui
    ctypes.windll.user32.keybd_event(code, 0, 3, 0)  # relâchement


def envoyer_iphone(cmd):
    global attente
    with cond:
        if time.time() - dernier_passage > 30:
            return "L’iPhone n’écoute pas : lance le raccourci « Écoute PC »."
        attente = (cmd, time.time())
        cond.notify_all()
    return "Envoyé à l’iPhone"


def attendre_commande():
    """Garde la requête de l'iPhone ouverte 25 s au maximum (long polling)."""
    global attente, ecouteur, dernier_passage
    with cond:
        ecouteur += 1
        moi = ecouteur
        dernier_passage = time.time()
        cond.notify_all()
        cond.wait_for(lambda: moi != ecouteur or attente, timeout=25)
        if moi != ecouteur or not attente:
            return "rien"
        cmd, heure = attente
        attente = None
        return cmd if time.time() - heure < 10 else "rien"


PAGE = Path(__file__).with_name("page.html")


class Serveur(BaseHTTPRequestHandler):
    def repondre(self, code, texte, genre="text/plain"):
        corps = texte if isinstance(texte, bytes) else texte.encode()
        self.send_response(code)
        self.send_header("Content-Type", genre + "; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corps)

    def route(self):
        url = urlparse(self.path)
        cle = parse_qs(url.query).get("k", [""])[0]
        return url.path, hmac.compare_digest(cle.encode(), CLE.encode())

    def do_GET(self):
        chemin, ok = self.route()
        if not ok:
            self.repondre(403, "Clé manquante ou incorrecte")
        elif chemin == "/":
            self.repondre(200, PAGE.read_bytes(), "text/html")
        elif chemin == "/info":
            self.repondre(200, json.dumps(musique.infos()), "application/json")
        elif chemin == "/pochette":
            image = musique.pochette
            genre = "image/png" if image.startswith(b"\x89PNG") else "image/jpeg"
            self.repondre(200 if image else 404, image, genre)
        elif chemin == "/ecoute":
            self.repondre(200, attendre_commande())
        else:
            self.repondre(404, "Introuvable")

    def do_POST(self):
        chemin, ok = self.route()
        cible, _, cmd = chemin.strip("/").partition("/")
        if not ok:
            self.repondre(403, "Clé manquante ou incorrecte")
        elif cible == "pc" and cmd in TOUCHES:
            if not musique.commande(cmd):  # volume, ou aucun lecteur détecté
                touche(TOUCHES[cmd])
            self.repondre(200, "Envoyé au PC")
        elif cible == "iphone" and cmd in ("playpause", "suivant", "precedent"):
            self.repondre(200, envoyer_iphone(cmd))
        else:
            self.repondre(404, "Commande inconnue")

    def log_message(self, *args):  # évite d'afficher la clé à chaque requête
        pass


def ip_locale():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


if __name__ == "__main__":
    if sys.platform != "win32":
        sys.exit("Ce script est prévu pour Windows.")
    serveur = ThreadingHTTPServer(("0.0.0.0", PORT), Serveur)
    ip = ip_locale()
    print(f"Sur ce PC      : http://localhost:{PORT}/?k={CLE}")
    print(f"Sur l'iPhone   : http://{ip}:{PORT}/?k={CLE}")
    print(f"Pour Raccourcis: http://{ip}:{PORT}/ecoute?k={CLE}")
    print("Ctrl+C pour arrêter.")
    serveur.serve_forever()
