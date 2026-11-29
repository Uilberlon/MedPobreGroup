# Rumo à Residência

Plataforma de estudo para residência médica, com foco nas provas da Bahia (SUS-BA e ENARE/Enamed) e cobertura das cinco grandes áreas: Clínica Médica, Cirurgia, Ginecologia e Obstetrícia, Pediatria e Medicina Preventiva/MFC.

**Abrir:** https://uilberlon.github.io/MedPobreGroup/

## O que tem
- Trilha de estudo com ~150 temas, marcação de estudado/dominado e revisões em 1, 7 e 30 dias
- Resumos completos em PDF
- Banco de questões comentadas (múltipla escolha e resposta curta, no formato SUS-BA)
- Simulados cronometrados
- Flashcards com repetição espaçada
- Editais, notas de corte da Bahia, especialidades e plano de estudo

O progresso fica salvo no navegador. Use **Exportar/Importar progresso** (aba Início) para levar o avanço entre aparelhos ou para a versão no Claude.

## Estrutura
- `index.html` — a plataforma (um único arquivo)
- `content/resumos.json`, `content/questoes.json`, `content/flashcards.json` — o conteúdo
- `pdf/` — os resumos em PDF
- `ferramentas/gera_pdf.py` — gera os PDFs a partir de `content/resumos.json`

Conteúdo autoral para estudo. Confira sempre doses e condutas na diretriz vigente.

## Como adicionar conteúdo
1. Escreva um lote em `lotes/lote-NN.json` (`resumos`, `questoes`, `flashcards`).
2. Rode `python3 ferramentas/integra_lote.py lotes/lote-NN.json` — atualiza `content/` e gera os PDFs em `pdf/`.
3. Faça commit e push: o GitHub Pages publica sozinho.
