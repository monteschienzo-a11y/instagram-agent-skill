// Editor embutido no editavel.html. Roda offline, no próprio navegador.
// ?slide=N mostra só um slide em tamanho real: é o que o render.py fotografa.
(function () {
  const slides = [...document.querySelectorAll('.slide')];
  const only = new URLSearchParams(location.search).get('slide');
  if (only) {
    document.body.className = 'puro';
    slides.forEach((s, i) => { if (i + 1 !== Number(only)) s.closest('.moldura').remove(); });
    return;
  }

  const blocked = document.body.dataset.bloqueado;
  const pending = s => !!blocked || /\{\{|\}\}/.test(s.textContent) || !!s.querySelector('.foto.vazia');

  // A faixa de rascunho some sozinha quando não resta campo {{...}} nem foto vazia.
  function refresh() {
    let left = 0;
    slides.forEach(s => {
      const p = pending(s);
      const band = s.querySelector('.faixa');
      if (p) left++;
      if (band) band.style.display = p ? '' : 'none';
      s.querySelectorAll('.pend').forEach(e => {
        if (!/\{\{|\}\}/.test(e.textContent)) e.replaceWith(...e.childNodes);
      });
    });
    const st = document.getElementById('estado');
    st.textContent = blocked ? `NÃO POSTAR: ${blocked}` : left ? `RASCUNHO: ${left} slide(s) com campo pendente` : stale() ? 'FALTA CONFERIR HOJE NO SITE' : 'Pronto para exportar';
    st.dataset.ok = left || stale() ? '0' : '1';
  }

  // Preço, tamanho e estoque só valem no dia em que alguém olhou o site.
  const today = () => { const d = new Date(); return new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };
  const stale = () => !['livre', today()].includes(document.body.dataset.conferido);
  const btn = document.getElementById('conferi');
  if (btn) btn.onclick = () => {
    const t = today();
    document.body.dataset.conferido = t;
    document.querySelectorAll('[data-dia]').forEach(e => { e.textContent = `${t.slice(8)}/${t.slice(5, 7)}`; });
    refresh();
  };

  slides.forEach(s => {
    s.querySelectorAll('[data-ed]').forEach(e => { e.contentEditable = 'true'; e.spellcheck = true; });
    s.addEventListener('input', refresh);
    s.querySelectorAll('.foto:not(.diagrama)').forEach(f => {
      f.title = 'Clique para trocar a foto';
      f.addEventListener('click', () => {
        const inp = document.createElement('input');
        inp.type = 'file'; inp.accept = 'image/*';
        inp.onchange = () => {
          const r = new FileReader();
          r.onload = () => {
            f.classList.remove('vazia');
            f.innerHTML = '<img alt="">';
            f.firstChild.src = r.result;
            refresh();
          };
          if (inp.files[0]) r.readAsDataURL(inp.files[0]);
        };
        inp.click();
      });
    });
  });

  async function toPng(slide) {
    const copy = slide.cloneNode(true);
    copy.querySelectorAll('[contenteditable]').forEach(e => e.removeAttribute('contenteditable'));
    copy.setAttribute('xmlns', 'http://www.w3.org/1999/xhtml');
    const css = document.getElementById('css-slide').textContent;
    const body = new XMLSerializer().serializeToString(copy);
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350"><foreignObject width="1080" height="1350">` +
      `<div xmlns="http://www.w3.org/1999/xhtml"><style><![CDATA[${css}]]></style>${body}</div></foreignObject></svg>`;
    const img = new Image();
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    await img.decode();
    await new Promise(r => setTimeout(r, 250)); // fontes embutidas terminam de carregar
    const c = document.createElement('canvas');
    c.width = 1080; c.height = 1350;
    c.getContext('2d').drawImage(img, 0, 0, 1080, 1350);
    return new Promise(r => c.toBlob(r, 'image/png'));
  }
  window.toPng = toPng;

  function save(blob, name) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }

  document.getElementById('exportar').onclick = async () => {
    for (let i = 0; i < slides.length; i++) {
      const pre = slides.some(pending) ? 'RASCUNHO-' : stale() ? 'CONFERIR-' : '';
      save(await toPng(slides[i]), `${pre}${String(i + 1).padStart(2, '0')}.png`);
      await new Promise(r => setTimeout(r, 350));
    }
  };
  document.getElementById('salvar').onclick = () => {
    save(new Blob(['<!doctype html>\n' + document.documentElement.outerHTML], { type: 'text/html' }), 'editavel.html');
  };
  document.querySelectorAll('[data-copiar]').forEach(b => {
    b.onclick = () => navigator.clipboard.writeText(document.getElementById(b.dataset.copiar).textContent)
      .then(() => { b.textContent = 'Copiado'; });
  });
  refresh();
})();
