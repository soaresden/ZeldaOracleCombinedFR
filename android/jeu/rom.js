/* La ROM du joueur : ses deux jeux (Europe), demandés une fois et gardés, puis le patch de la langue choisie et
   les options, comme le fait la page web (docs/index.html). L'appli ne contient aucun jeu, seulement les patchs. */
'use strict';
const JEUX = { ages: 0x5933e3fa, seasons: 0xdbac1357 };

const TABLE = new Uint32Array(256).map((_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n; });
function crc32(o) { let c = -1; for (let i = 0; i < o.length; i++) c = TABLE[(c ^ o[i]) & 255] ^ (c >>> 8); return (c ^ -1) >>> 0; }
const u32 = (o, p) => (o[p] | o[p + 1] << 8 | o[p + 2] << 16 | o[p + 3] << 24) >>> 0;

/** Appliquer un patch BPS. */
function appliquerBps(source, patch) {
  let p = 4;
  const nombre = () => { let n = 0, d = 1; for (;;) { const x = patch[p++]; n += (x & 127) * d; if (x & 128) return n; d *= 128; n += d; } };
  const signe = () => { const n = nombre(); return (n & 1 ? -1 : 1) * Math.floor(n / 2); };
  if (String.fromCharCode(...patch.subarray(0, 4)) !== 'BPS1') throw new Error(dit('patch illisible', 'unreadable patch'));
  const taille = nombre(), large = nombre(), fin = patch.length - 12, note = nombre();
  if (large > 8388608 || crc32(patch.subarray(0, patch.length - 4)) !== u32(patch, fin + 8)) throw new Error(dit('patch abîmé', 'damaged patch'));
  const sortie = new Uint8Array(large);
  p += note;
  if (taille !== source.length || crc32(source) !== u32(patch, fin)) throw new Error(dit('ce ne sont pas les bonnes ROM', 'not the right ROMs'));
  let o = 0, ds = 0, dc = 0;
  while (p < fin) {
    const x = nombre(), n = Math.floor(x / 4) + 1;
    if ((x & 3) === 0) { sortie.set(source.subarray(o, o + n), o); o += n; }
    else if ((x & 3) === 1) { sortie.set(patch.subarray(p, p + n), o); p += n; o += n; }
    else if ((x & 3) === 2) { ds += signe(); sortie.set(source.subarray(ds, ds + n), o); ds += n; o += n; }
    else { dc += signe(); for (let i = 0; i < n; i++) sortie[o++] = sortie[dc++]; }
  }
  if (crc32(sortie) !== u32(patch, fin + 4)) throw new Error(dit('le patch s’est mal appliqué', 'the patch went wrong'));
  return sortie;
}

/** Les ROM Game Boy d'un zip. */
async function* dansLeZip(o) {
  let f = o.length - 22;
  while (f >= 0 && u32(o, f) !== 0x06054b50) f--;
  if (f < 0) return;
  let p = u32(o, f + 16);
  for (let i = o[f + 10] | o[f + 11] << 8; i > 0 && u32(o, p) === 0x02014b50; i--) {
    const mode = o[p + 10] | o[p + 11] << 8, serre = u32(o, p + 20), large = u32(o, p + 24), l = o[p + 28] | o[p + 29] << 8;
    const suite = (o[p + 30] | o[p + 31] << 8) + (o[p + 32] | o[p + 33] << 8), ici = u32(o, p + 42);
    const nom = new TextDecoder().decode(o.subarray(p + 46, p + 46 + l));
    p += 46 + l + suite;
    if (!/\.gbc?$/i.test(nom) || large > 8388608) continue;
    const debut = ici + 30 + (o[ici + 26] | o[ici + 27] << 8) + (o[ici + 28] | o[ici + 29] << 8), morceau = o.slice(debut, debut + serre);
    if (mode === 0) yield morceau;
    else if (mode === 8) yield new Uint8Array(await new Response(new Blob([morceau]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
  }
}

const prendre = async nom => { const r = await fetch(nom).catch(() => null); return r && r.ok ? new Uint8Array(await r.arrayBuffer()) : null; };
const enJson = o => JSON.parse(new TextDecoder().decode(o));

/** Les ROM d'un fichier choisi : lui-même, ou celles du zip. */
async function lesRoms(f) {
  const o = new Uint8Array(await f.arrayBuffer()), roms = [];
  if (u32(o, 0) === 0x04034b50) for await (const r of dansLeZip(o)) roms.push(r); else roms.push(o);
  return roms;
}

/** Les deux jeux : gardés d'une autre fois, ou demandés maintenant. */
const jeux = {};
async function trouverLesJeux() {
  for (const g in JEUX) { const r = relire('rom-' + g); if (r && crc32(r) === JEUX[g]) jeux[g] = r; }
  if (jeux.ages && jeux.seasons) return;
  montrerRoms(); page('roms');
  return new Promise(fini => {
    const champ = $('#fichier'), verdict = $('#verdict');
    champ.onchange = async () => {
      const fichiers = [...champ.files];
      if (!fichiers.length) return;
      verdict.textContent = dit('Un instant…', 'One moment…');
      let vues = 0, bonnes = 0, titre = '';
      try {
        for (const f of fichiers) for (const r of await lesRoms(f)) {
          vues++;
          const c = crc32(r), g = Object.keys(JEUX).find(k => JEUX[k] === c);
          if (!g) { titre = String.fromCharCode(...r.subarray(0x134, 0x143)).replace(/[^ -~]/g, '').trim(); continue; }
          bonnes++; jeux[g] = r;
          if (!boite.ecrire('rom-' + g, enTexte(r))) dire(dit('Pas assez de place : il faudra la redonner la prochaine fois', 'Not enough room: you will have to give it again next time'));
        }
        verdict.textContent = bonnes ? '' : !vues ? dit('Il n’y a pas de jeu Game Boy dans ce zip.', 'There is no Game Boy game in this zip.')
          : /ZELDA|NAYRU|DIN/i.test(titre) ? dit('C’est bien un Zelda, mais pas la bonne version : il faut la version Europe, avec les 5 langues.', 'That is a Zelda, but not the right version: it has to be the European one, with 5 languages.')
            : dit('Ce n’est pas le bon jeu.', 'This is not the right game.');
      } catch (e) { verdict.textContent = dit('Ce fichier ne se lit pas', 'This file cannot be read') + ' (' + e.message + ').'; }
      champ.value = '';
      montrerRoms();
      if (jeux.ages && jeux.seasons) fini();
    };
  });
}
function montrerRoms() {
  for (const g in JEUX) {
    $('#rom-' + g).classList.toggle('la', !!jeux[g]);
    $('#rom-' + g + ' span').textContent = jeux[g] ? dit('C’est bon !', 'Got it!') : dit('Manquant', 'Missing');
  }
}

/** Le jeu prêt : les deux ROM bout à bout, le patch de la langue, puis un octet par option et la somme de contrôle. */
let nu = null;                                              // { langue, crc, rom } : patché, sans les options (changer une option va vite)
async function fabriquer() {
  const l = config.langue, crc = parseInt(catalogue.manifeste.patches[l].targetCrc32, 16);
  if (!nu || nu.langue !== l || nu.crc !== crc) {
    const patch = await lePatch(l), source = new Uint8Array(4194304);
    if (!patch) throw new Error(dit('patch introuvable', 'patch not found'));
    source.set(jeux.ages, 0); source.set(jeux.seasons, 2097152);
    nu = { langue: l, crc, rom: appliquerBps(source, patch) };
    if (crc !== u32(patch, patch.length - 8)) throw new Error(dit('patch d’une autre version', 'patch from another version'));
  }
  const rom = nu.rom.slice(), sig = parseInt(catalogue.options.signatureOffset, 16);
  if (String.fromCharCode(...rom.subarray(sig, sig + 8)) !== catalogue.options.signature) throw new Error(dit('options illisibles', 'unreadable options'));
  for (const o of catalogue.options.options) rom[parseInt(o.offset, 16)] = utile(o) ? Number(valeur(o)) : 0;
  let s = 0;
  for (let k = 0; k < rom.length; k++) if (k !== 0x14e && k !== 0x14f) s += rom[k];
  rom[0x14e] = s >> 8 & 255; rom[0x14f] = s & 255;
  return rom;
}
