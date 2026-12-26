# Revisão · carrossel "Você calça 39, 40 ou 41?"

Conta: @sall.outlet.10 · 5 slides, 1080x1350 · sugestão: segunda, 28/12/2026
Situação: **aguardando revisão. Nada foi publicado nem agendado.**

## No dia de postar, nesta ordem

1. Abra `editavel.html` no Chrome (baixe o arquivo antes; ele funciona sem internet).
2. Clique nos 3 links do topo e veja se preço, tamanho e estoque ainda batem.
3. **Bateu tudo:** clique em "Conferi hoje". A data muda sozinha na arte e na legenda.
   **Algum preço mudou:** clique no texto e corrija no slide do par, no slide 5 e na legenda.
   **Algum par vendeu:** não poste assim. Peça a versão sem ele.
4. Clique em "Exportar PNG 1080x1350". Saem 5 arquivos, de `01.png` a `05.png`. Se o Chrome perguntar, permita vários downloads.
5. No Metricool: suba os 5 na ordem, cole a legenda e cole um texto alternativo por slide. Sem música.

Os PNGs desta pasta valem para 26/12, data escrita no slide 5. Arquivo com nome `CONFERIR-` ou `RASCUNHO-` não vai ao ar.

## O que foi conferido no site em 26/12/2026

| Slide | Par | Preço | No Pix | Tamanho | Condição | Estoque |
|---|---|---|---|---|---|---|
| 2 | [Nike Downshifter 13 preto](https://www.salloutlet.com/produto/nike-downshifter) | R$ 180,00 | R$ 171,00 | 39 | Seminovo | peça única |
| 3 | [Nike Downshifter 13 Branco](https://www.salloutlet.com/produto/nike-downshifter-13) | R$ 200,00 | R$ 190,00 | 40 | Seminovo | peça única |
| 4 | [Tênis Nike winflo 11](https://www.salloutlet.com/produto/tenis-nike-winflo-11) | R$ 270,00 | R$ 256,50 | 41 | Seminovo | peça única |

Registro com horário em `conferencia.json`. As 4 fotos são as das páginas dos produtos; só houve corte e redução, sem retoque e sem IA.

## Para decidir antes de aprovar

- [ ] **Roxo:** não há código de cor oficial no projeto, e o site é preto e dourado. Usei `#6A2BD9` e `#1C0B36`. São as primeiras linhas de `tools/carousels/estilo.css`.
- [ ] **Condição:** a página de cada par diz "Seminovo", mas o cartão da vitrine mostra "Seminovo" e "Usado" juntos. Confirmar qual vale.
- [ ] **"Nike de corrida":** é a linha dos modelos Downshifter e Winflo. O site não usa essa palavra.
- [ ] **Repetição:** o `log.md` não registra carrossel de Adidas nem de chuteira. Conferir no Metricool se algum destes 3 pares já está na fila.

## Mudar algo mais fundo

Texto, foto e ordem ficam em `tools/carousels/specs/2026-12-28-nike-corrida.json`. Depois:

```bash
node tools/carousels/conferir.js tools/carousels/specs/2026-12-28-nike-corrida.json
```

```bash
python3 tools/carousels/render.py tools/carousels/specs/2026-12-28-nike-corrida.json
```

O primeiro compara a arte com o site e só carimba a data se tudo bater. O segundo gera os arquivos e põe a faixa "NÃO PUBLICAR" se faltar dado, foto ou conferência do dia.

Aprovado e postado, acrescente em `.claude/instagram/log.md`:
`- 2026-12-28 · SALL Outlet · carrossel 5 slides · capa "VOCÊ CALÇA 39, 40 OU 41?" (58) · Nike de corrida seminovos · preços conferidos no dia`
