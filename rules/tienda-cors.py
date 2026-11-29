# Fixtures de la regla tienda.cors.origen-reflejado (rules/tienda-cors.yml).
#
# Formato de semgrep --test (anotación en el comentario justo encima de la línea):
#   ruleid + el id de la regla → la regla DEBE marcar la línea siguiente (vulnerable).
#   ok + el id de la regla     → la regla NO debe marcar la línea siguiente (seguro).
# Si la regla deja pasar un caso vulnerable o marca uno seguro, el test falla.
#
# Este archivo es vulnerable a propósito y no se ejecuta: el SAST del gate lo
# ignora por .semgrepignore (rules/), y semgrep --test lo usa como prueba.
from flask import Flask, jsonify, request

app = Flask(__name__)
ORIGENES_PERMITIDOS = {"https://tienda.ucp.edu.co", "https://admin.tienda.ucp.edu.co"}


# =============================================================================
# FIXTURE 1 · VULNERABLE: la regla DEBE marcar estos casos
# =============================================================================

# Caso real del Lab 1 (demos/sesion-2/02-tienda/app.py#cabeceras): refleja
# cualquier origen y además permite credenciales.
@app.after_request
def cabeceras_inseguras(resp):
    origen = request.headers.get("Origin")
    if origen:
        # ruleid: tienda.cors.origen-reflejado
        resp.headers["Access-Control-Allow-Origin"] = origen
        resp.headers["Access-Control-Allow-Credentials"] = "true"
    return resp


# Variante: copia directa con valor por defecto.
@app.get("/catalogo")
def catalogo_inseguro():
    resp = jsonify([])
    # ruleid: tienda.cors.origen-reflejado
    resp.headers["Access-Control-Allow-Origin"] = request.headers.get("Origin", "*")
    return resp


# Variante: lectura con índice en vez de .get().
def reflejar_con_indice(resp):
    origen = request.headers["Origin"]
    # ruleid: tienda.cors.origen-reflejado
    resp.headers["Access-Control-Allow-Origin"] = origen
    return resp


# Variante: un "control" que no controla nada (solo revisa que exista).
def solo_revisa_que_exista(resp):
    origen = request.headers.get("Origin", "")
    if origen != "":
        # ruleid: tienda.cors.origen-reflejado
        resp.headers["Access-Control-Allow-Origin"] = origen
    return resp


# =============================================================================
# FIXTURE 2 · SEGURO: la regla NO debe marcar estos casos (falsos positivos
# que hay que evitar para que el equipo no aprenda a ignorar el gate)
# =============================================================================

# El control del requisito: lista blanca explícita + Vary: Origin.
@app.after_request
def cabeceras_seguras(resp):
    origen = request.headers.get("Origin")
    if origen in ORIGENES_PERMITIDOS:
        # ok: tienda.cors.origen-reflejado
        resp.headers["Access-Control-Allow-Origin"] = origen
        resp.headers["Access-Control-Allow-Credentials"] = "true"
    resp.headers["Vary"] = "Origin"
    return resp


# Lista blanca combinada con otra condición.
def lista_blanca_compuesta(resp):
    origen = request.headers.get("Origin")
    if origen and origen in ORIGENES_PERMITIDOS:
        # ok: tienda.cors.origen-reflejado
        resp.headers["Access-Control-Allow-Origin"] = origen
    return resp


# Origen fijo: no depende de la petición.
def origen_fijo(resp):
    # ok: tienda.cors.origen-reflejado
    resp.headers["Access-Control-Allow-Origin"] = "https://tienda.ucp.edu.co"
    return resp


# Se lee el Origin pero para otra cosa (registro), no para la cabecera CORS.
def solo_registra(resp):
    origen = request.headers.get("Origin")
    app.logger.info("petición desde %s", origen)
    # ok: tienda.cors.origen-reflejado
    resp.headers["Access-Control-Allow-Origin"] = "https://tienda.ucp.edu.co"
    return resp
