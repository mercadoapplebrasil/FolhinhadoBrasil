#!/usr/bin/env python3
"""Copia o index.html do artefato "Folhinha do Brasil" para este repositório.

Uso:  python3 -I tools/espelhar.py <arquivo index.html baixado do artefato>

O arquivo baixado do artefato vem dentro de uma ou duas "cascas" de visualização
(um <!doctype html>...<body> a mais no começo e </body></html> a mais no fim).
Este script tira as cascas, confere se a página está inteira e só então grava o
index.html da raiz do repositório. Se algo não bater, não grava nada e sai com erro.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
LISTAS = ["const EV=", "const LOG=", "const CONG=", "const PROM=", "const PROMD=",
          "const USD=", "const IBOV=", "const SELIC=", "const IPCA12="]


def falha(msg):
    print("ERRO: " + msg)
    sys.exit(1)


def aplicar_padrao(h):
    """Devolve o padrão dos sites (ícones, tema, link de pular, main...) se a página do artefato não o tiver.
    Veja tools/aplicar-padrao.py. Se algum trecho não for achado, avisa e grava a página como veio."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("padrao", RAIZ / "tools" / "aplicar-padrao.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for antigo, novo in mod.trocas(h):
            h = h.replace(antigo, novo, 1)
        for aviso in getattr(mod, "AVISOS", []):
            print("aviso (padrão): " + aviso)
    except SystemExit as e:
        print("aviso: padrão dos sites não aplicado (%s)" % e)
    return h


def main():
    if "--forcar" not in sys.argv:
        falha("desativado desde 10/12/2026: o index.html do repositório é a fonte do site e a página do artefato "
              "não tem os blocos que entraram depois (dólar ao vivo, faixa de cotações, semana). "
              "Só rode com --forcar se souber que a página do artefato está completa.")
    sys.argv.remove("--forcar")
    if len(sys.argv) != 2:
        falha("informe o caminho do index.html baixado do artefato")
    h = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    if "<!DOCTYPE html>" not in h:
        falha("não achei o começo da página (<!DOCTYPE html>)")
    h = h[h.index("<!DOCTYPE html>"):]
    h = re.sub(r"</html>(\s*</body></html>)+\s*$", "</html>\n", h)
    if not h.endswith("\n"):
        h += "\n"
    if h.count("<!DOCTYPE html>") != 1 or h.count("</html>") != 1:
        falha("a página não ficou com um começo e um fim só")
    if "<title>Folhinha do Brasil</title>" not in h:
        falha("título diferente do esperado")
    if 'href="https://folhinhadobrasil.com.br/"' not in h:
        falha("endereço canônico sumiu do <head>")
    for nome in LISTAS:
        if h.count(nome) != 1:
            falha("lista ausente ou repetida: " + nome)
    if len(h) < 40000:
        falha("página pequena demais (%d caracteres)" % len(h))
    scripts = re.findall(r"<script>(.*?)</script>", h, re.S)
    if not scripts:
        falha("não achei o script da página")
    node = shutil.which("node")
    if node:
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as f:
            f.write(scripts[-1])
        r = subprocess.run([node, "--check", f.name], capture_output=True, text=True)
        if r.returncode != 0:
            falha("o script da página tem erro de sintaxe:\n" + r.stderr[:600])
    else:
        print("aviso: node não encontrado, sintaxe do script não conferida")
    h = aplicar_padrao(h)
    destino = RAIZ / "index.html"
    atual = destino.read_text(encoding="utf-8") if destino.exists() else ""
    if atual == h:
        print("sem mudança: index.html já está igual ao artefato")
        return
    destino.write_text(h, encoding="utf-8")
    print("index.html atualizado (%d caracteres)" % len(h))


if __name__ == "__main__":
    main()
