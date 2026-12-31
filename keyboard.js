// Copyright (c) 2026 Samuel Vargas
// SPDX-License-Identifier: AGPL-3.0-or-later

function alternarMayusculas() {
    const botones = document.querySelectorAll(".language-char");
    const shift = document.getElementById("language-shift");

    const mayusculas = shift.getAttribute("aria-pressed") === "false";

    botones.forEach(boton => {
        if (mayusculas) {
            boton.textContent = convertirMayuscula(boton.textContent.trim());
        } else {
            boton.textContent = boton.textContent.trim().toLowerCase();
        }
    });

    shift.setAttribute("aria-pressed", String(mayusculas));
}
function establecerVisibilidad(oculto) {
    const teclado = document.getElementById("language-keyboard");
    const boton = document.getElementById("language-toggle");

    teclado.hidden = oculto;

    if (oculto) {
        boton.textContent = "Mostrar teclado ▼";
    } else {
        boton.textContent = "Ocultar teclado ▲";
    }
}
function alternarTeclado() {
    const teclado = document.getElementById("language-keyboard");
    const oculto = !teclado.hidden;

    establecerVisibilidad(oculto);

    pycmd("language-keyboard:" + idiomaActivo + ":" + oculto);
}

function insertarCaracter(caracter) {
    const campo = document.getElementById("typeans");

    if (campo) {
        campo.setRangeText(
            caracter,
            campo.selectionStart,
            campo.selectionEnd,
            "end"
        );
        campo.focus();
        campo.dispatchEvent(new Event("input", { bubbles: true }));
    }
}
function configurarAtajos(atajos) {
    const campoRespuesta = document.getElementById("typeans");

    if (campoRespuesta) {
        campoRespuesta.addEventListener("keydown", function (event) {

            if (event.altKey && !event.ctrlKey && !event.metaKey) {

                const caracter = atajos[event.code];

                if (caracter) {
                    event.preventDefault();
                    event.stopPropagation();

                    if (event.shiftKey) {
                        insertarCaracter(convertirMayuscula(caracter));
                    } else {
                        insertarCaracter(caracter);
                    }
                }
            }
        });
    }
}

var idiomaActivo;

function convertirMayuscula(caracter) {
    return caracter === "\u00df" ? "\u1e9e" : caracter.toUpperCase();
}

function iniciarTeclado(config) {
    idiomaActivo = config.idioma;
    configurarAtajos(config.atajos);
    establecerVisibilidad(config.oculto);
}
