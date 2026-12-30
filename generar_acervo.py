#!/usr/bin/env python3
"""Acervo Eureka: un Word por noticia, nombre = titulo, sin repetir.
Lee noticias.json, guarda en acervo/AAAA-MM-DD/TITULO.docx
Registro de enlaces ya guardados: acervo/registro.json
"""
import json, re, pathlib, datetime, urllib.request, io
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = pathlib.Path(__file__).parent
ACERVO = BASE / "acervo"
REGISTRO = ACERVO / "registro.json"

def nombre_archivo(titulo):
    n = re.sub(r'[\\/:*?"<>|]', '', titulo).strip().upper()
    n = re.sub(r'\s+', ' ', n)
    return (n[:140].rstrip() or "SIN TITULO") + ".docx"

def descargar_imagen(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return io.BytesIO(r.read())
    except Exception:
        return None

def crear_word(noticia, destino):
    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name = "Calibri"
    estilo.font.size = Pt(12)
    p = doc.add_paragraph()
    r = p.add_run(f"ÁREA ACADÉMICA: {noticia.get('area','')}")
    r.bold = True; r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x8A, 0x6D, 0x00)
    p = doc.add_paragraph()
    r = p.add_run(f"Palabras Clave: {noticia.get('palabras_clave','')}")
    r.bold = True; r.font.size = Pt(11)
    p = doc.add_paragraph()
    r = p.add_run(noticia["titulo"].upper())
    r.bold = True; r.font.size = Pt(18)
    if noticia.get("img"):
        img = descargar_imagen(noticia["img"])
        if img:
            try:
                doc.add_picture(img, width=Inches(6))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            except Exception:
                pass
    texto = (noticia.get("texto_completo_es") or "").strip()
    if texto:
        for parrafo in texto.split("\n"):
            if parrafo.strip():
                p = doc.add_paragraph(parrafo.strip())
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    else:
        p = doc.add_paragraph(noticia.get("resumen_largo") or noticia.get("resumen", ""))
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p = doc.add_paragraph("Nota: la fuente no permitió bajar el texto completo. "
                              "Aquí va el resumen. La noticia completa está en el enlace de abajo.")
        p.runs[0].italic = True
    doc.add_paragraph()
    p = doc.add_paragraph()
    r = p.add_run(f"{noticia.get('fuente','')} — {noticia.get('fecha_texto','')}")
    r.bold = True
    doc.add_paragraph(f"Leer en la fuente: {noticia.get('link','')}")
    doc.save(destino)

def main():
    noticias = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
    ACERVO.mkdir(exist_ok=True)
    registro = set()
    if REGISTRO.exists():
        registro = set(json.loads(REGISTRO.read_text(encoding="utf-8")))
    hoy = datetime.date.today().isoformat()
    carpeta = ACERVO / hoy
    carpeta.mkdir(exist_ok=True)
    nuevas = 0
    for n in noticias:
        if n.get("link") in registro:
            continue
        destino = carpeta / nombre_archivo(n["titulo"])
        if destino.exists():
            destino = carpeta / (destino.stem + " (2).docx")
        crear_word(n, destino)
        registro.add(n.get("link"))
        nuevas += 1
    REGISTRO.write_text(json.dumps(sorted(registro), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Acervo {hoy}: {nuevas} documentos nuevos, {len(registro)} en total")

if __name__ == "__main__":
    main()
