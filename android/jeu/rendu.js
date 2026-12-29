/* L'image du jeu, au choix : des pixels nets, le filtre Eagle, ou l'écran d'une vraie Game Boy Color.
   L'émulateur donne toujours les couleurs pures ; tout le reste se passe ici. */
'use strict';
const L = 160, HT = 144;
const RENDUS = [
  { id: 'net', fr: 'Pixels nets', en: 'Sharp pixels', frDesc: 'Des carrés parfaits, des couleurs vives.', enDesc: 'Perfect squares, bright colours.' },
  { id: 'eagle', fr: 'Eagle', en: 'Eagle', frDesc: 'Des contours arrondis, des couleurs vives.', enDesc: 'Rounded outlines, bright colours.' },
  { id: 'gbc', fr: 'Game Boy Color', en: 'Game Boy Color', frDesc: 'L’écran d’époque : couleurs ternes et lignes.', enDesc: 'The original screen: dull colours and lines.' }
];

/** Eagle : chaque pixel devient quatre ; un coin prend la couleur de ses trois voisins s'ils sont pareils.
    Un point tout seul ou le bout d'un trait fin ne bougent pas : le filtre d'origine les effaçait. */
function eagle(s, w, h, d) {
  for (let y = 0; y < h; y++) {
    const m = y * w, a = y ? m - w : m, b = y < h - 1 ? m + w : m;
    for (let x = 0, i = y * w * 4; x < w; x++, i += 2) {
      const g = x ? x - 1 : x, e = x < w - 1 ? x + 1 : x;
      const C = s[m + x], N = s[a + x], S = s[b + x], O = s[m + g], E = s[m + e], NO = s[a + g], NE = s[a + e], SO = s[b + g], SE = s[b + e];
      const fin = (C === N) + (C === S) + (C === O) + (C === E) + (C === NO) + (C === NE) + (C === SO) + (C === SE) < 2;
      d[i] = !fin && O === NO && NO === N ? NO : C;
      d[i + 1] = !fin && N === NE && NE === E ? NE : C;
      d[i + w * 2] = !fin && O === SO && SO === S ? SO : C;
      d[i + w * 2 + 1] = !fin && E === SE && SE === S ? SE : C;
    }
  }
}

/** Les couleurs de l'écran de la console, pour les 32 768 couleurs possibles : chacune déteint sur les autres. */
const terne = i => { const r = i & 31, v = i >> 5 & 31, b = i >> 10 & 31; return (255 << 24 | (r * 3 + v * 2 + b * 11 >> 1) << 16 | (v * 3 + b << 1) << 8 | r * 13 + v * 2 + b >> 1) >>> 0; };
let ternes = null;
function ternir(s, d) {
  if (!ternes) ternes = Uint32Array.from({ length: 32768 }, (_, i) => terne(i));
  for (let i = 0; i < s.length; i++) { const c = s[i]; d[i] = ternes[c >> 3 & 31 | (c >> 11 & 31) << 5 | (c >> 19 & 31) << 10]; }
}

/** Un instant gardé (save state) par une appli d'avant : l'émulateur y range ses 32 couleurs déjà ternies, puis les
    mêmes telles que le jeu les a écrites (deux octets chacune). On remet les couleurs pures, même si une partie l'est déjà. */
const pure = i => (255 << 24 | (i >> 10 & 31) << 19 | (i >> 5 & 31) << 11 | (i & 31) << 3) >>> 0;
function raviver(etat) {
  const mots = new Uint32Array(etat.buffer, etat.byteOffset, etat.length >> 2), brutes = new Uint16Array(etat.buffer, etat.byteOffset, etat.length >> 1);
  for (let o = 0; o + 48 <= mots.length; o++) {
    let i = 0;
    for (; i < 32; i++) { const c = brutes[o * 2 + 64 + i], m = mots[o + i]; if (m !== terne(c) && m !== pure(c)) break; }
    if (i === 32) while (i--) mots[o + i] = pure(brutes[o * 2 + 64 + i]);
  }
  return etat;
}

class Rendu {
  constructor(toile) {
    this.toile = toile; this.ctx = toile.getContext('2d', { alpha: false });
    this.petite = document.createElement('canvas'); this.petite.width = L; this.petite.height = HT;      // l'image telle quelle
    this.pctx = this.petite.getContext('2d', { alpha: false });
    const image = (w, h) => { const im = this.pctx.createImageData(w, h); im.mots = new Uint32Array(im.data.buffer); return im; };
    this.un = image(L, HT); this.deux = new Uint32Array(L * HT * 4); this.quatre = image(L * 4, HT * 4);
    this.source = new Uint32Array(L * HT);
    this.genre = 'net'; this.k = 1;
  }

  /** Le rendu voulu, et la taille d'un pixel du jeu à l'écran (entière, sauf pour Eagle). */
  regler(genre, k) {
    this.genre = genre; this.k = Math.max(1, Math.round(k));
    const n = genre === 'net' ? 1 : genre === 'eagle' ? 4 : this.k;
    if (this.toile.width !== L * n) { this.toile.width = L * n; this.toile.height = HT * n; }
    this.toile.classList.toggle('lisse', genre === 'eagle');
    if (genre === 'gbc') this.grille = this.lignes(this.ctx, this.k);
  }

  /** Les fentes entre les pixels de l'écran : une ligne sombre sous chacun, une plus légère à sa droite. */
  lignes(ctx, k) {
    const c = document.createElement('canvas'), g = c.getContext('2d'), gros = Math.max(1, Math.round(k / 6));
    c.width = c.height = k;
    g.fillStyle = '#fff'; g.fillRect(0, 0, k, k);
    if (k > 2) { g.fillStyle = '#dcdcdc'; g.fillRect(k - gros, 0, gros, k); }
    if (k > 1) { g.fillStyle = '#b0b0b0'; g.fillRect(0, k - gros, k, gros); }
    return ctx.createPattern(c, 'repeat');
  }

  /** Une image de l'émulateur (rouge, vert, bleu, 255). */
  montrer(octets) {
    this.source.set(new Uint32Array(octets.buffer, octets.byteOffset, L * HT));
    this.peindre(this.ctx, this.genre, this.k, this.grille);
  }

  peindre(ctx, genre, k, grille, x = 0, y = 0) {
    if (genre === 'eagle') {
      eagle(this.source, L, HT, this.deux); eagle(this.deux, L * 2, HT * 2, this.quatre.mots);
      ctx.putImageData(this.quatre, 0, 0);
      return;
    }
    if (genre === 'gbc') ternir(this.source, this.un.mots); else this.un.mots.set(this.source);
    if (ctx.canvas.width === L) { ctx.putImageData(this.un, 0, 0); return; }
    this.pctx.putImageData(this.un, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(this.petite, -x * k, -y * k, L * k, HT * k);
    if (grille) { ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = grille; ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height); ctx.globalCompositeOperation = 'source-over'; }
  }

  /** L'image telle quelle, pour la vignette d'une sauvegarde. */
  nue() { this.un.mots.set(this.source); this.pctx.putImageData(this.un, 0, 0); return this.petite; }

  /** Une vignette : un morceau de l'image, avec des pixels aussi gros que dans le jeu. */
  vignette(toile, genre, k) {
    const r = devicePixelRatio || 1, w = toile.width = Math.round(toile.clientWidth * r), h = toile.height = Math.round(toile.clientHeight * r), g = toile.getContext('2d', { alpha: false });
    const n = Math.max(1, Math.round(k), Math.ceil(w / L), Math.ceil(h / HT)), [x, y] = this.coin(Math.min(L, Math.ceil(w / n)), Math.min(HT, Math.ceil(h / n)));
    if (genre === 'eagle') {
      const c = document.createElement('canvas'); c.width = L * 4; c.height = HT * 4;
      this.peindre(c.getContext('2d', { alpha: false }), genre, 4);
      g.imageSmoothingEnabled = true; g.drawImage(c, x * 4, y * 4, w / n * 4, h / n * 4, 0, 0, w, h);
    } else this.peindre(g, genre, n, genre === 'gbc' && this.lignes(g, n), x, y);
  }

  /** Le morceau où il y a le plus à voir (le plus de changements de couleur). */
  coin(w, h) {
    let mieux = [0, 0], plus = -1;
    for (let y = 0; y <= HT - h; y += 8) for (let x = 0; x <= L - w; x += 8) {
      let n = 0;
      for (let j = y; j < y + h; j += 2) for (let i = x + 1; i < x + w; i++) if (this.source[j * L + i] !== this.source[j * L + i - 1]) n++;
      if (n > plus) { plus = n; mieux = [x, y]; }
    }
    return mieux;
  }
}
