/* Les mises à jour du jeu : au démarrage, l'appli regarde la page web (docs/patches/manifest.json). Si les patchs y
   sont plus récents, la pause le propose ; rien ne se fait sans un appui. On télécharge le patch (2 Mo,
   les 5 langues) et la liste des options, on vérifie, on garde. L'appli ne change pas, et on peut revenir à son patch
   à elle. Rangés à côté des sauvegardes : maj-zoc (le patch), majfiche (son manifeste et ses options).
   (Avant la 2.4 : un patch par langue. Ces applis-là lisent encore « patches » dans le manifeste.) */
'use strict';
let deLAppli = null, enPlace = false, nouvelle = null;      // le catalogue de l'appli ; une mise à jour est-elle en place ; celle qui attend

const plusVieille = (a, b) => { const [x, y] = [a, b].map(v => String(v || 0).split('.').map(Number)); for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) < (y[i] || 0); return false; };
const memePatch = (a, b) => a.game.targetCrc32 === b.game.targetCrc32;
const bonManifeste = m => m && /^\d+(\.\d+){1,2}$/.test(m.version) && m.game && /^[0-9a-f]{8}$/.test(m.game.targetCrc32);

/** Au démarrage : la mise à jour gardée si elle n'est pas plus vieille que l'appli ; sinon, les patchs de l'appli. */
async function choisirCatalogue() {
  const manifeste = enJson(await prendre('patches/manifest.json')), options = enJson(await prendre('options.json'));
  catalogue = deLAppli = { version: manifeste.version, manifeste, options };
  try {
    const f = enJson(relire('majfiche'));
    if (bonManifeste(f.manifeste) && !plusVieille(f.manifeste.version, manifeste.version) && !memePatch(f.manifeste, manifeste)) {
      catalogue = { version: f.manifeste.version, manifeste: f.manifeste, options: f.options }; enPlace = true;
    }
  } catch (e) { /* rien de gardé, ou abîmé */ }
}
const lePatch = async () => enPlace ? relire('maj-zoc') : prendre('patches/zoc.bps');

/** Regarder la page web. Pas de réseau, pas de réponse : on n'en parle pas. */
async function chercherMaj() {
  try {
    const m = enJson(await prendre('maj/manifest.json'));
    if (!bonManifeste(m) || plusVieille(m.version, catalogue.version) || memePatch(m, catalogue.manifeste)) return;
    nouvelle = m;
    montrerMaj();
    const nom = m.version + m.game.targetCrc32;
    if (reglages.majvue === nom) return;                    // (annoncée une fois ; ensuite, elle attend dans la pause)
    reglages.majvue = nom; montrerReglages();
    dire(dit('Une mise à jour est là', 'An update is out'), dit('Voir', 'See'), () => { $('#mot').classList.remove('vu'); ouvrir(); });
  } catch (e) { /* une autre fois */ }
}

function montrerMaj() {
  $('#numero').textContent = 'Zelda Oracles ' + catalogue.version + '. ';
  $('#maj').hidden = !nouvelle;
  $('#majretour').hidden = !enPlace || !!nouvelle;
  if (nouvelle) {
    const b = $('#majfaire'); b.disabled = false;
    b.textContent = nouvelle.version === catalogue.version ? dit('Installer la mise à jour', 'Install the update') : dit('Passer à la version ', 'Update to version ') + nouvelle.version;
    deuxFois(b, () => dit('Partie enregistrée ? Appuie encore', 'Game saved? Tap again'), installer);
  }
  if (enPlace) {
    $('#majretour').textContent = dit('Revenir à la version ', 'Go back to version ') + deLAppli.version;
    deuxFois($('#majretour'), () => dit('Sûr ? Appuie encore', 'Sure? Tap again'), () => { garderAuto(); boite.ecrire('majfiche', ''); location.reload(); });
  }
}

async function installer() {
  const b = $('#majfaire');
  b.disabled = true;
  try {
    b.textContent = dit('Un instant…', 'One moment…');
    const options = await prendre('maj/options.json'), p = options && await prendre('maj/zoc.bps');
    if (!p) throw new Error(dit('pas de réseau', 'no network'));
    if (u32(p, p.length - 8) !== parseInt(nouvelle.game.targetCrc32, 16) || crc32(p.subarray(0, p.length - 4)) !== u32(p, p.length - 4)) throw new Error(dit('réessaie dans quelques minutes', 'try again in a few minutes'));
    garderAuto();
    boite.ecrire('majfiche', '');                           // (coupé au milieu : l'appli reprend ses propres patchs)
    if (!boite.ecrire('maj-zoc', enTexte(p))) throw new Error(dit('pas assez de place', 'not enough room'));
    if (!boite.ecrire('majfiche', enTexte(new TextEncoder().encode(JSON.stringify({ manifeste: nouvelle, options: enJson(options) }))))) throw new Error(dit('pas assez de place', 'not enough room'));
    location.reload();
  } catch (e) { montrerMaj(); dire(dit('La mise à jour n’a pas marché : ', 'The update did not work: ') + e.message); }
}
