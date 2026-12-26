# Calendário editorial · SALL Outlet · 28/12/2026 a 03/01/2027

**RASCUNHO. Nada agendado.** Só segunda tem arte pronta para revisão; os outros dias são roteiro.
Horário: usar o melhor horário que o Metricool mostrar para a conta. Não há dado de audiência no projeto para sugerir um.

| Dia | Tipo | Capa | Fotos reais (página do produto) | Depende do site no dia? |
|---|---|---|---|---|
| Seg 28 | Seleção esportiva | VOCÊ CALÇA 39, 40 OU 41? | Downshifter 13 preto e branco, Winflo 11 | Sim: preço, tamanho, estoque |
| Ter 29 | Conservação | NUNCA LAVE TÊNIS BRANCO NA MÁQUINA | Downshifter 13 branco | Não |
| Qua 30 | Guia de tamanho | VOCÊ MEDE SEU PÉ EM 3 PASSOS | Winflo 11 | Não |
| Qui 31 | Produto | VOCÊ CALÇA 38? TEM DOIS. | New Balance 574, Nike Full Force Low | Sim |
| Sex 01 | Conservação | NUNCA GUARDE SEU TÊNIS ÚMIDO | New Balance 574 | Não |
| Sáb 02 | Produto | SÓ 1 PAR. É 41. | Downshifter 14 | Sim |
| Dom 03 | Guia de tamanho | VOCÊ FICA ENTRE 40 E 41? | Full Force Low | Não |

Sem Adidas e sem chuteira na semana inteira. Sexta é feriado e o post não tem preço: ninguém precisa conferir estoque.

## Roteiros

Uma chamada só por post. Dias de produto: "Garante o seu: link na bio". Dias de dica e de tamanho: "Veja os tênis: link na bio". Todos assinam "SALL Outlet — exclusividade e estilo."
Valores entre `{{ }}` são preenchidos no dia, olhando o site. O que foi visto em 26/12 está só como referência.

### Seg 28 · pronto para revisão
Pasta `2026-12-28-nike-corrida/`, com arte, legenda, texto alternativo e `REVISAO.md`.

### Ter 29 · Nunca lave tênis branco na máquina
1. Capa. Apoio: "Três passos na mão resolvem."
2. **Tira cadarço e palmilha.** Escova seca primeiro, para soltar a poeira.
3. **Água, sabão neutro, escova macia.** Movimento leve. Sem máquina e sem cloro.
4. **Seca na sombra.** Papel branco dentro para puxar a umidade. Sol forte e secador, não.
5. Resumo dos 3 passos e CTA.

Legenda: Nunca lave tênis branco na máquina. Três passos na mão resolvem. / Escova seca, sabão neutro, sombra. Na dúvida, vale o que diz a etiqueta do tênis. / Os seminovos da loja estão no link da bio.

### Qua 30 · Você mede seu pé em 3 passos
1. Capa. Apoio: "O número muda de marca para marca. A medida do seu pé, não."
2. **Calcanhar na parede.** Pé em cima de uma folha, com a meia que você usa.
3. **Marca o dedo mais longo.** Mede da parede até a marca, em centímetros. Faz nos dois pés.
4. **Compara com a etiqueta.** Olha os centímetros na etiqueta de um tênis que já te serve.
5. Resumo e CTA.

Não publicar tabela de número para centímetros sem a medida real das peças: {{loja medir a palmilha de cada par}}.

### Qui 31 · Você calça 38? Tem dois.
1. Capa com os dois pares.
2. **New Balance 574 Navy Blue**, 38 · {{preço}} · {{condição}} (em 26/12: R$ 170,00, seminovo)
3. **Nike Full Force Low**, 38 · {{preço}} · {{condição}} (em 26/12: R$ 200,00, seminovo)
4. Etiqueta com os dois, data da conferência e CTA.

Se um dos dois vender, a capa deixa de ser verdade: trocar por "VOCÊ CALÇA 38?".

### Sex 01 · Nunca guarde seu tênis úmido
1. Capa. Apoio: "Umidade parada vira cheiro e mofo."
2. **Chegou, abriu.** Afrouxa o cadarço e deixa o tênis respirar antes de guardar.
3. **Papel dentro.** Segura o formato e puxa a umidade. Troca se molhar.
4. **Lugar seco e com ar.** Saco plástico fechado prende a umidade.
5. Resumo e CTA.

### Sáb 02 · Só 1 par. É 41.
1. Capa: Nike Downshifter 14.
2. **De perto.** Foto de detalhe: {{pedir à loja; o site só tem 1 foto deste par}}
3. Etiqueta: tamanho {{41}} · condição {{seminovo}} · preço {{R$ 250,00 em 26/12}}
4. CTA.

### Dom 03 · Você fica entre 40 e 41?
1. Capa. Apoio: "Três perguntas antes de escolher."
2. **Mediu no fim do dia?** O pé incha ao longo do dia. Mede à noite.
3. **Qual pé é maior?** Muita gente tem um maior que o outro. Escolhe pelo maior.
4. **Vai usar com qual meia?** Meia grossa pede mais espaço.
5. Resumo e CTA.

## Como produzir cada dia

1. Copiar `tools/carousels/specs/modelo-produto.json`, trocar data, textos e fotos.
2. Foto só da página do produto ou enviada pela loja, em `assets/carrosseis/<data>-<slug>/`, sem metadados.
3. Rodar `conferir.js` (dias com preço) e depois `render.py`. Faltou algo, a arte sai com a faixa "NÃO PUBLICAR".
