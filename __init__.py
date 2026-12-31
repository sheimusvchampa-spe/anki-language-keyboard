# Copyright (c) 2026 Samuel Vargas
# SPDX-License-Identifier: AGPL-3.0-or-later

from aqt import gui_hooks, mw
from pathlib import Path
from html import escape
import json

ruta = Path(__file__).parent
javascript = (ruta / "keyboard.js").read_text(encoding="utf-8")
plantilla = (ruta / "keyboard.html").read_text(encoding="utf-8")
estilos = (ruta / "keyboard.css").read_text(encoding="utf-8")


def obtener_configuracion():
    config = mw.addonManager.getConfig(__name__)
    if "atajos" in config:
        perfil = config["idiomas"]["fr"]
        perfil["atajos"].update(config.pop("atajos"))
        perfil["atajos"].setdefault("KeyX", "\u2019")
        perfil["atajos"].setdefault("KeyL", "l\u2019")
        perfil["teclado_oculto"] = config.pop("teclado_oculto", False)
        config.pop("migracion_1_1_0", None)
        mw.addonManager.writeConfig(__name__, config)
    return config


def seleccionar_idioma(nombre, idiomas):
    coincidencias = [
        (len(mazo), idioma, perfil)
        for idioma, perfil in idiomas.items()
        for mazo in perfil["mazos"]
        if nombre == mazo or nombre.startswith(mazo + "::")
    ]
    if not coincidencias:
        return None
    return max(coincidencias, key=lambda item: item[0])[1:]


def mostrar_teclado(html, card, context):
    if context != "reviewQuestion":
        return html

    config = obtener_configuracion()
    nombre = mw.col.decks.name(card.odid or card.did)
    seleccionado = seleccionar_idioma(nombre, config["idiomas"])

    if seleccionado is None:
        idioma = config.get("idioma_predeterminado")
        if idioma not in config["idiomas"]:
            return html
        seleccionado = idioma, config["idiomas"][idioma]

    idioma, perfil = seleccionado
    columnas = max(2, min(16, int(perfil["columnas"])))

    botones = "".join(
        '<button type="button" class="language-char" '
        'onmousedown="event.preventDefault()" '
        'onclick="insertarCaracter(this.textContent.trim())">'
        + escape(caracter) + '</button>'
        for caracter in perfil["caracteres"]
    )

    contenido = plantilla.replace("<!-- BOTONES -->", botones)
    contenido = contenido.replace("{{COLUMNAS}}", str(columnas))
    contenido = contenido.replace("{{SHIFT_INICIO}}", str(columnas // 2))
    contenido = contenido.replace("{{SHIFT_FIN}}", str(columnas // 2 + 2))

    datos = json.dumps({
        "idioma": idioma,
        "atajos": perfil["atajos"],
        "oculto": perfil["teclado_oculto"]
    }).replace("<", "\\u003c")

    return (
        html + f"<style>{estilos}</style>" + contenido
        + f"<script>{javascript}\niniciarTeclado({datos});</script>"
    )


def guardar_visibilidad(handled, message, context):
    if handled[0] or context is not mw.reviewer:
        return handled

    partes = message.split(":")
    if len(partes) != 3 or partes[0] != "language-keyboard":
        return handled

    _, idioma, oculto = partes
    config = obtener_configuracion()

    if idioma not in config["idiomas"] or oculto not in ("true", "false"):
        return handled

    config["idiomas"][idioma]["teclado_oculto"] = oculto == "true"
    mw.addonManager.writeConfig(__name__, config)
    return (True, None)


gui_hooks.card_will_show.append(mostrar_teclado)
gui_hooks.webview_did_receive_js_message.append(guardar_visibilidad)
