#!/usr/bin/env node
/* Confere no site, como visitante, os produtos de um carrossel.

     node tools/carousels/conferir.js tools/carousels/specs/<spec>.json

   Compara preço, Pix, tamanho, condição e estoque de cada página com o spec.
   Tudo bate: grava "conferido_em" de hoje no spec e a evidência em conferencia.json.
   Algo mudou: mostra a diferença, não carimba e sai com 1. Só lê páginas públicas,
   sem login, e não registra visita nas estatísticas da loja. */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const file = process.argv[2];
  const spec = JSON.parse(fs.readFileSync(file, 'utf8'));
  if (!(spec.produtos || []).length) { console.error('Spec sem "produtos" para conferir.'); process.exit(1); }
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 1100 }, locale: 'pt-BR' });
  await ctx.route(/site_visits|trackevents|__l5e\/events/, r => r.abort());

  const rows = await Promise.all(spec.produtos.map(async want => {
    const page = await ctx.newPage();
    let text = '';
    // O cadastro que a própria vitrine baixa é quem diz a condição; o selo "SEMINOVO" é só etiqueta.
    const slug = new URL(want.url).pathname.split('/').pop();
    let record;
    page.on('response', async r => {
      if (!/\/rest\/v1\/products/.test(r.url())) return;
      try { record = [].concat(await r.json()).find(x => x.slug === slug && x.condition) || record; } catch {}
    });
    try {
      await page.goto(want.url, { waitUntil: 'domcontentloaded', timeout: 30000 });
      await page.waitForSelector('text=/Peça única|esgotado|TAMANHO/i', { timeout: 20000 });
      text = (await page.innerText('body')).split(/O que clientes dizem/i)[0];
    } catch (e) { return { ...want, ok: false, diferencas: ['página não carregou'] }; }
    const lines = text.split('\n').map(s => s.replace(/\u00a0/g, ' ').trim()).filter(Boolean);
    const pixAt = lines.findIndex(l => /^no Pix/i.test(l));
    const sizeAt = lines.findIndex(l => /^TAMANHO/i.test(l));
    const sizes = [];
    for (let i = sizeAt + 1; sizeAt >= 0 && /^\d{2}([.,]5)?$/.test(lines[i] || ''); i++) sizes.push(lines[i]);
    const seen = {
      preco: lines[pixAt - 2], pix: lines[pixAt - 1], tamanho: sizes.join(', '),
      condicao: record ? String(record.condition).toUpperCase() : 'cadastro não lido',
      selo: lines.find(l => /^(NOVO|SEMINOVO|USADO)$/.test(l)) || '',
      estoque: /esgotado/i.test(text) ? 'ESGOTADO' : /Peça única/i.test(text) ? 'peça única' : 'disponível',
    };
    const diferencas = ['preco', 'pix', 'tamanho', 'condicao']
      .filter(k => seen[k] !== want[k]).map(k => `${k}: arte "${want[k]}", site "${seen[k]}"`);
    if (record && record.stock < 1) seen.estoque = 'ESGOTADO';
    if (seen.estoque === 'ESGOTADO') diferencas.push('ESGOTADO: tirar da arte');
    return { nome: want.nome, url: want.url, visto: seen, ok: !diferencas.length, diferencas };
  }));
  await browser.close();

  const now = new Date();
  const day = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Sao_Paulo' }).format(now);
  const ok = rows.every(r => r.ok);
  const out = path.join(__dirname, '..', '..', 'out', 'carrosseis', `${spec.data}-${spec.slug}`);
  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(out, 'conferencia.json'),
    JSON.stringify({ conferido_em: now.toISOString(), tudo_bate: ok, produtos: rows }, null, 2) + '\n');
  rows.forEach(r => console.log(r.ok ? 'OK   ' : 'MUDOU', r.nome, r.ok ? Object.values(r.visto).join(' | ') : '\n      ' + r.diferencas.join('\n      ')));
  spec.conferido_em = ok ? day : '';
  fs.writeFileSync(file, JSON.stringify(spec, null, 2) + '\n');
  console.log(ok ? `\nTudo bate. Carimbado ${day}. Agora rode o render.py.` : '\nNÃO POSTAR. Corrija o spec e confira de novo.');
  process.exit(ok ? 0 : 1);
})();
