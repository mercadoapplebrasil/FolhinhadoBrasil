#!/usr/bin/env python3
"""Confere fichas/dados.json antes de publicar (Ficha dos Eleitos). Sai com erro se algo fugir das regras do FICHAS.md.
Uso: python3 tools/fichas_valida.py [arquivo]
Regras conferidas:
- degraus e casas só com os nomes fixos; id único; nome, cargo e casa preenchidos;
- todo processo tem tribunal, número, área, degrau e link https de fonte OFICIAL (lista DOMINIOS);
- a situação da pessoa é o degrau mais grave entre os processos ativos ("Encerrado" não conta); sem processo ativo = "Nada encontrado";
- datas em AAAA-MM-DD; histórico com degraus válidos; "mudou" e "agenda" com data e texto.
"""
import datetime
import json, re, sys, os
from urllib.parse import urlparse

GRAUS = ["Nada encontrado", "Investigado", "Denunciado", "Réu", "Condenado, cabe recurso", "Condenado definitivo", "Encerrado"]
CASAS = ["STF", "Ministros", "Senado", "Câmara"]
AREAS = ["Criminal", "Improbidade", "Eleitoral"]
# só fonte oficial: tribunais, Ministério Público, Congresso e governo
DOMINIOS = (".jus.br", ".mp.br", ".leg.br", ".gov.br", ".def.br")
class _Data:
    """Data ISO que existe no calendário (2026-02-31 e 2026-13-45 não passam)."""
    @staticmethod
    def match(s):
        s = str(s or "")
        if not re.match(r"^\d{4}-\d{2}-\d{2}($|T)", s):
            return None
        try:
            return datetime.date.fromisoformat(s[:10])
        except ValueError:
            return None


DATA = _Data


def peso(g):
    i = GRAUS.index(g)
    return 0 if i == 6 else i


def oficial(u):
    try:
        p = urlparse(u)
    except Exception:
        return False
    return p.scheme == "https" and any(p.netloc.lower().endswith(d) for d in DOMINIOS)


def valida(d):
    erros, ids = [], set()
    for i, p in enumerate(d.get("pessoas", [])):
        quem = p.get("id") or f"pessoa {i}"
        for k in ("id", "nome", "cargo", "casa", "situacao"):
            if not p.get(k):
                erros.append(f"{quem}: falta {k}")
        if p.get("id") in ids:
            erros.append(f"{quem}: id repetido")
        ids.add(p.get("id"))
        if p.get("casa") not in CASAS:
            erros.append(f"{quem}: casa fora da lista ({p.get('casa')})")
        if p.get("situacao") not in GRAUS[:6]:
            erros.append(f"{quem}: situação fora da lista ({p.get('situacao')})")
            continue
        if p.get("conferido") and not DATA.match(p["conferido"]):
            erros.append(f"{quem}: data de conferência inválida")
        pd = p.get("pedidos")
        if pd:
            if not isinstance(pd.get("arquivados"), int) or not oficial(pd.get("fonte", "")):
                erros.append(f"{quem}: pedidos sem número de arquivados ou sem fonte oficial")
            for x in pd.get("em_analise", []):
                if not x.get("numero") or not oficial(x.get("fonte", "")):
                    erros.append(f"{quem}: pedido em análise sem número ou sem fonte oficial")
        maior = 0
        for x in p.get("processos", []):
            proc = f"{quem} / {x.get('tribunal', '?')} {x.get('numero', '?')}"
            for k in ("tribunal", "numero", "area", "degrau", "fonte"):
                if not x.get(k):
                    erros.append(f"{proc}: falta {k}")
            if x.get("degrau") not in GRAUS[1:]:
                erros.append(f"{proc}: degrau fora da lista ({x.get('degrau')})")
                continue
            if x.get("area") not in AREAS:
                erros.append(f"{proc}: área fora da lista ({x.get('area')})")
            if not oficial(x.get("fonte", "")):
                erros.append(f"{proc}: fonte não é https de site oficial ({x.get('fonte')})")
            for k in ("inicio", "data_andamento"):
                if x.get(k) and not DATA.match(x[k]):
                    erros.append(f"{proc}: {k} inválido")
            for h in x.get("historico", []):
                if not DATA.match(h.get("data", "")) or h.get("para") not in GRAUS or (h.get("de") and h["de"] not in GRAUS):
                    erros.append(f"{proc}: histórico inválido {h}")
            maior = max(maior, peso(x["degrau"]))
        if peso(p["situacao"]) != maior:
            erros.append(f"{quem}: situação '{p['situacao']}' não bate com o processo ativo mais grave ('{GRAUS[maior]}')")
    for bloco in ("mudou", "agenda"):
        for m in d.get(bloco, []):
            if not DATA.match(m.get("data", "")) or not m.get("texto"):
                erros.append(f"{bloco}: item sem data ou texto {m}")
            if m.get("id") and m["id"] not in ids:
                erros.append(f"{bloco}: id desconhecido {m['id']}")
            if m.get("fonte") and not oficial(m["fonte"]):
                erros.append(f"{bloco}: fonte não oficial {m['fonte']}")
    for c in d.get("cobertura", {}):
        if c not in CASAS:
            erros.append(f"cobertura: casa fora da lista ({c})")
    return erros


if __name__ == "__main__":
    arq = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fichas", "dados.json")
    d = json.load(open(arq, encoding="utf-8"))
    e = valida(d)
    for x in e:
        print("ERRO:", x)
    print(f"{len(d.get('pessoas', []))} fichas, {len(e)} erros")
    sys.exit(1 if e else 0)
