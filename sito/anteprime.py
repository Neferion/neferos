#!/usr/bin/env python3
"""Rifà le due immagini che compaiono quando si condivide il link del sito, in sito/originali/anteprima-LINGUA.jpg.

    python3 sito/anteprime.py CARTELLA_DEL_SITO_COSTRUITO      (servono playwright e Chrome)
"""
import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

FRASI = {"it": ("", "Siediti e gioca.", "Un Linux per giocare, gratuito. Ti dice prima se un gioco parte."),
         "en": ("en/", "Sit down and play.", "A free Linux for playing. It tells you beforehand whether a game runs.")}
servizio = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=sys.argv[1]))
threading.Thread(target=servizio.serve_forever, daemon=True).start()
with sync_playwright() as p:
    chrome = p.chromium.launch(channel="chrome", args=["--no-sandbox"])
    for lingua, (dove, titolo, frase) in FRASI.items():
        pagina = chrome.new_page(viewport={"width": 1200, "height": 630})
        pagina.goto(f"http://127.0.0.1:{servizio.server_port}/{dove}")
        pagina.evaluate("""([titolo, frase]) => {
            const menu = document.querySelector('.menu'), marchio = document.querySelector('.marchio').cloneNode(true)
            document.querySelector('.barra').remove(); menu.replaceChildren(marchio, Object.assign(document.createElement('h1'), { textContent: titolo }), Object.assign(document.createElement('p'), { textContent: frase }))
            marchio.style.cssText = 'font-size:30px;color:#f3f0e8;text-decoration:none;margin-bottom:26px'; marchio.firstChild.width = marchio.firstChild.height = 38
            menu.children[1].style.fontSize = '70px'; menu.children[2].style.cssText = 'font-size:26px;line-height:1.4;margin-top:24px'
            document.querySelector('.cielo').style.cssText = 'min-height:630px;padding-block:0'
        }""", [titolo, frase])
        pagina.wait_for_timeout(900)
        file = Path(__file__).resolve().parent / f"originali/anteprima-{lingua}.jpg"
        pagina.screenshot(path=file, type="jpeg", quality=88)
        print(file, file.stat().st_size)
    chrome.close()
