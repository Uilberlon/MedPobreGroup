"""Integra um lote de conteúdo à plataforma Rumo à Residência.

Uso: python3 ferramentas/integra_lote.py lotes/lote-N.json

O arquivo do lote tem o formato:
{"resumos":[{tema, area, atualizado, blocos, refs}], "questoes":[...], "flashcards":[...]}

- Resumos: substituem o tema existente (mesmo "tema") e ganham "arquivo" (nome do PDF).
- Questões e flashcards: substituem itens com o mesmo "id" e acrescentam os novos.
- Gera os PDFs dos resumos do lote em pdf/.
Imprime a lista de PDFs gerados (para upload como assets na versão do Claude).
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from gera_pdf import build, slug

RAIZ = Path(__file__).resolve().parent.parent
C = RAIZ / "content"

def carregar(nome):
    p = C / nome
    return json.loads(p.read_text()) if p.exists() else []

def salvar(nome, dados):
    (C / nome).write_text(json.dumps(dados, ensure_ascii=False))

def main(arq):
    lote = json.loads(Path(arq).read_text())
    res = {r["tema"]: r for r in carregar("resumos.json")}
    gerados = []
    for r in lote.get("resumos", []):
        r = dict(r); r["fonte"] = "autoral"; r["arquivo"] = slug(r["tema"]) + ".pdf"
        antigo = res.get(r["tema"], {})
        if antigo.get("pdf") and not r.get("pdf"):
            r.pop("pdf", None)  # PDF mudou: o link antigo do Claude não vale mais
        res[r["tema"]] = r
        out = RAIZ / "pdf" / r["arquivo"]
        build(r, out); gerados.append(str(out))
    salvar("resumos.json", list(res.values()))
    for nome, chave in (("questoes.json", "questoes"), ("flashcards.json", "flashcards")):
        atual = carregar(nome); idx = {x["id"]: i for i, x in enumerate(atual)}
        for x in lote.get(chave, []):
            if x["id"] in idx: atual[idx[x["id"]]] = x
            else: idx[x["id"]] = len(atual); atual.append(x)
        salvar(nome, atual)
    print(json.dumps({"pdfs": gerados, "resumos": len(res),
                      "questoes": len(carregar("questoes.json")),
                      "flashcards": len(carregar("flashcards.json"))}, ensure_ascii=False))

if __name__ == "__main__":
    main(sys.argv[1])
