import re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="API Conversor SLER",
    description="Motor de conversión de texto lineal a formato SLER (Lectura Recíproca Silábica en bustrofedón).",
    version="1.0.1",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SolicitudSLER(BaseModel):
    texto: str = Field(..., description="Texto original en español a convertir.")
    ancho_linea: int = Field(58, ge=25, le=120, description="Ancho máximo por línea.")

VOCALES_FUERTES = set("aeoáéóíúAEOÁÉÓÍÚ")
VOCALES_DEBILES = set("iuüIUÜ")
VOCALES = VOCALES_FUERTES | VOCALES_DEBILES
GRUPOS_INSEPARABLES = {
    "bl", "br", "cl", "cr", "dr", "fl", "fr", "gl", "gr", "pl", "pr", "tr", "ch", "ll", "rr"
}

def separar_silabas_es(palabra: str) -> list[str]:
    if len(palabra) <= 3:
        return [palabra]
    n = len(palabra)
    cortes = [0]
    i = 0
    while i < n:
        while i < n and palabra[i] not in VOCALES:
            i += 1
        if i >= n:
            break
        while i + 1 < n and palabra[i + 1] in VOCALES:
            if palabra[i] in VOCALES_FUERTES and palabra[i + 1] in VOCALES_FUERTES:
                break
            i += 1
        c_ini = i + 1
        c_fin = c_ini
        while c_fin < n and palabra[c_fin] not in VOCALES:
            c_fin += 1
        if c_fin >= n:
            break
        num_cons = c_fin - c_ini
        if num_cons == 1:
            cortes.append(c_ini)
        elif num_cons == 2:
            par = palabra[c_ini:c_fin].lower()
            cortes.append(c_ini if par in GRUPOS_INSEPARABLES else c_ini + 1)
        elif num_cons >= 3:
            par_final = palabra[c_fin - 2:c_fin].lower()
            cortes.append(c_fin - 2 if par_final in GRUPOS_INSEPARABLES else c_fin - 1)
        i = c_fin
    cortes.append(n)
    silabas = [palabra[cortes[k]:cortes[k + 1]] for k in range(len(cortes) - 1) if cortes[k] < cortes[k + 1]]
    return silabas if silabas else [palabra]

def silabear_token(token: str) -> list[str]:
    match = re.match(r"^([^\wáéíóúüñÁÉÍÓÚÜÑ]*)(.*?)([^\wáéíóúüñÁÉÍÓÚÜÑ]*)$", token)
    if not match:
        return [token]
    prefijo, nucleo, sufijo = match.groups()
    if not nucleo:
        return [token]
    silabas = separar_silabas_es(nucleo)
    silabas[0] = prefijo + silabas[0]
    silabas[-1] = silabas[-1] + sufijo
    return silabas

def invertir_token_puntuacion(token: str) -> str:
    mapa_espejo = {"¡": "!", "!": "¡", "¿": "?", "?": "¿", "(": ")", ")": "(", "«": "»", "»": "«"}
    m_ini = re.match(r"^([¡¿(\[«\"'—-]+)(.*)$", token)
    ini = m_ini.group(1) if m_ini else ""
    resto = m_ini.group(2) if m_ini else token
    m_fin = re.match(r"^(.*?)([.,;:!?)\]»\"'—-]+)$", resto)
    cuerpo = m_fin.group(1) if m_fin else resto
    fin = m_fin.group(2) if m_fin else ""
    nuevo_ini = "".join(mapa_espejo.get(c, c) for c in reversed(fin))
    nuevo_fin = "".join(mapa_espejo.get(c, c) for c in reversed(ini))
    return f"{nuevo_ini}{cuerpo}{nuevo_fin}"

def convertir_a_sler(texto: str, ancho: int = 58) -> list[str]:
    texto_limpio = re.sub(r"\s+", " ", texto.strip())
    if not texto_limpio:
        return []
    palabras = texto_limpio.split(" ")
    lineas_crudas = []
    linea_actual = ""
    for palabra in palabras:
        candidato = f"{linea_actual} {palabra}".strip()
        if len(candidato) <= ancho:
            linea_actual = candidato
        else:
            silabas = silabear_token(palabra)
            if len(silabas) > 1:
                acumulado = ""
                indice_corte = 0
                for i, sil in enumerate(silabas[:-1]):
                    prueba = f"{linea_actual} {acumulado}{sil}-".strip()
                    if len(prueba) <= ancho:
                        acumulado += sil
                        indice_corte = i + 1
                    else:
                        break
                if indice_corte > 0:
                    lineas_crudas.append(f"{linea_actual} {acumulado}-".strip())
                    linea_actual = "-" + "".join(silabas[indice_corte:])
                    continue
            if linea_actual:
                lineas_crudas.append(linea_actual)
            linea_actual = palabra
    if linea_actual:
        lineas_crudas.append(linea_actual)

    resultado = []
    for idx, linea in enumerate(lineas_crudas):
        if idx % 2 == 0:
            resultado.append(linea)
        else:
            tokens = linea.split(" ")
            tokens_invertidos = [invertir_token_puntuacion(t) for t in reversed(tokens)]
            resultado.append(" ".join(tokens_invertidos).rjust(ancho))
    return resultado

@app.post("/api/convertir")
@app.post("/convertir")
def endpoint_convertir(datos: SolicitudSLER):
    lineas = convertir_a_sler(datos.texto, datos.ancho_linea)
    return {
        "formato": "SLER-Silabico-v1",
        "ancho_linea": datos.ancho_linea,
        "total_lineas": len(lineas),
        "resultado_texto": "\n".join(lineas),
        "lineas": lineas,
    }
