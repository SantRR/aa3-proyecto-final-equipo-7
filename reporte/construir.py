"""Arma el reporte: reporte.md -> reporte.html (pandoc) -> PDF (Chrome sin interfaz), con índice paginado y números de página.

Uso (desde la raíz del repositorio): python reporte/construir.py
Requiere pandoc (https://pandoc.org), Google Chrome, pypdf y reportlab.
"""
import io, os, re, shutil, subprocess, sys
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

AQUI = os.path.dirname(os.path.abspath(__file__))
PANDOC = os.environ.get("PANDOC") or shutil.which("pandoc") or r"D:\uni\tools\pandoc-3.6.4\pandoc.exe"
CHROME = os.environ.get("CHROME") or r"C:\Program Files\Google\Chrome\Application\chrome.exe"
NOMBRE = "AA3_Proyecto_Final_Equipo_7.pdf"
HTML, PDF_TMP, PDF = (os.path.join(AQUI, n) for n in ("reporte.html", "_sin_paginas.pdf", NOMBRE))
PAGINAS_PRELIMINARES = 3   # portada, resumen e índice: no se numeran


def pandoc():
    subprocess.run([PANDOC, "reporte.md", "-o", HTML, "--standalone", "--embed-resources", "--mathml", "--number-sections",
                    "--css", "estilo.css", "--resource-path", AQUI, "--metadata", "pagetitle=AA3 Proyecto Final Equipo 7"],
                   cwd=AQUI, check=True)


def titulos(html):
    """(id, número, texto, nivel) de cada h1/h2 numerado, en orden."""
    salida = []
    for m in re.finditer(r'<h([12]) [^>]*id="([^"]+)"[^>]*>(.*?)</h\1>', html, re.S):
        nivel, ident, cuerpo = int(m.group(1)), m.group(2), m.group(3)
        num = re.search(r'header-section-number">([\d.]+)<', cuerpo)
        texto = re.sub(r"<[^>]+>", "", re.sub(r'<span class="header-section-number">[\d.]+</span>', "", cuerpo)).strip()
        if num or nivel == 1:
            salida.append((ident, num.group(1) if num else "", texto, nivel))
    return salida


def poner_indice(paginas):
    html = open(HTML, encoding="utf-8").read()
    items, abierto = [], False
    for ident, num, texto, nivel in titulos(html):
        if texto.startswith("Índice") or texto.startswith("Resumen"):
            continue
        pag = f'<span class="pag">{paginas.get(ident, "")}</span>'
        li = f'<li><a href="#{ident}">{(num + "&nbsp;&nbsp;") if num else ""}{texto}</a>{pag}'
        if nivel == 1:
            items.append(("</ul></li>" if abierto else "</li>" if items else "") + li)
            abierto = False
        else:
            items.append(("" if abierto else "<ul>") + li + "</li>")
            abierto = True
    items.append("</ul></li>" if abierto else "</li>")
    html = re.sub(r"<p>«TOC»</p>", "<ul>" + "".join(items) + "</ul>", html)
    open(HTML, "w", encoding="utf-8").write(html)


def chrome():
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF_TMP}",
                    "file:///" + HTML.replace("\\", "/")], check=True, capture_output=True)


def buscar_paginas():
    """Página (numerada desde el cuerpo) donde aparece cada título."""
    html = open(HTML, encoding="utf-8").read()
    textos = [re.sub(r"\s+", " ", p.extract_text() or "") for p in PdfReader(PDF_TMP).pages]
    paginas, desde = {}, PAGINAS_PRELIMINARES
    for ident, num, texto, nivel in titulos(html):
        clave = re.sub(r"\s+", " ", f"{num} {texto}".strip())[:40]
        for i in range(desde, len(textos)):
            if clave in textos[i]:
                paginas[ident], desde = i - PAGINAS_PRELIMINARES + 1, i
                break
    return paginas, len(textos)


def numerar():
    escritor = PdfWriter(clone_from=PDF_TMP)
    for i, pagina in enumerate(escritor.pages):
        if i >= PAGINAS_PRELIMINARES:
            buf = io.BytesIO()
            w, h = float(pagina.mediabox.width), float(pagina.mediabox.height)
            c = canvas.Canvas(buf, pagesize=(w, h))
            c.setFont("Helvetica", 9); c.setFillGray(0.35)
            c.drawCentredString(w / 2, 28, str(i - PAGINAS_PRELIMINARES + 1))
            c.drawString(64, 28, "AA3 · Proyecto final · Equipo 7")
            c.save(); buf.seek(0)
            pagina.merge_page(PdfReader(buf).pages[0])
    escritor.add_metadata({"/Title": "Detección automática de EPP en obras de construcción · Equipo 7",
                           "/Author": "Edgar Ivan Galvez Ortega; Santiago Romo Rubio"})
    with open(PDF, "wb") as fh:
        escritor.write(fh)
    os.remove(PDF_TMP)


if __name__ == "__main__":
    pandoc(); chrome()
    paginas, total = buscar_paginas()
    pandoc(); poner_indice(paginas); chrome()
    paginas2, total = buscar_paginas()
    assert paginas2 == paginas, "El índice cambió la paginación"
    numerar()
    print(f"{NOMBRE}: {total} páginas en total; cuerpo hasta la página {paginas.get('referencias', '?')} (sin contar portada, resumen ni índice)")
    faltan = [t for i, _, t, _ in titulos(open(HTML, encoding='utf-8').read()) if i not in paginas]
    if faltan:
        print("Títulos sin página en el índice:", faltan, file=sys.stderr)
