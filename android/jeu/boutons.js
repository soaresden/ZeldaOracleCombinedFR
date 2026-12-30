/* Les boutons d'une manette, ou ceux d'une console Android : lequel fait quoi (la page « Boutons » de la pause).
   Une action garde toujours au moins un bouton : on ne peut pas se retrouver sans A, sans Start ou sans la pause.
   Rangé dans les réglages (reglages.boutons) ; rien n'y est écrit tant qu'on n'a rien changé. */
'use strict';
const RACCOURCIS = ['sauver', 'charger'], ACTIONS = ['A', 'B', 'start', 'select', 'menu', ...RACCOURCIS, 'reculer', 'avancer'];
// Les numéros sont ceux du navigateur : 0 est le bouton qu'Android appelle A, 1 B, 2 X, 3 Y ; de 12 à 15, la croix.
// D'office, la disposition de la Game Boy : A à droite, B en bas (ou à gauche). L1 rembobine, R1 avance vite, L2 sauve,
// R2 charge ; un stick qu'on enfonce ouvre la pause (comme le bouton Retour d'Android).
const DOFFICE = { A: [1, 3], B: [0, 2], start: [9], select: [8], menu: [10, 11, 16], sauver: [6], charger: [7], reculer: [4], avancer: [5] };
const CROIX = { 12: 'up', 13: 'down', 14: 'left', 15: 'right' };
const nomBouton = i => ['A', 'B', 'X', 'Y', 'L1', 'R1', 'L2', 'R2', 'Select', 'Start', 'L3', 'R3'][i] || (i === 16 ? 'Home' : 'n° ' + i);

const bonsBoutons = b => !!b && ACTIONS.every(a => Array.isArray(b[a]) && b[a].length && b[a].every(i => Number.isInteger(i) && i >= 0 && !CROIX[i]));
const lesTouches = () => bonsBoutons(reglages.boutons) ? reglages.boutons : DOFFICE;
/** Ce que demandent les boutons tenus (des numéros) : les actions, et les directions. */
function demande(tenus) {
  const t = lesTouches(), veut = new Set(ACTIONS.filter(a => t[a].some(i => tenus.has(i))));
  for (const i in CROIX) if (tenus.has(+i)) veut.add(CROIX[i]);
  return veut;
}

/** Donner un bouton à une action. S'il était le premier d'une autre, les deux s'échangent. */
function donner(action, i) {
  const t = {}; for (const a of ACTIONS) t[a] = [...lesTouches()[a]];
  if (t[action][0] === i) return;
  const autre = ACTIONS.find(a => a !== action && t[a].includes(i));
  if (autre && t[autre][0] === i) { t[autre][0] = t[action][0]; t[action][0] = i; }
  else { if (autre) t[autre] = t[autre].filter(x => x !== i); t[action] = [i]; }
  garderBoutons(t);
}
function garderBoutons(t) {
  if (t) reglages.boutons = t; else delete reglages.boutons;
  montrerReglages(); montrerBoutons();
}

/* ---- Sauver et charger sans passer par la pause : une place à part, et un bouton tenu une demi-seconde ---- */
const appuis = {};                                          // le début de chaque appui ; Infinity : déjà servi, à relâcher
/** `veut` : ce que la manette demande ; `compte` : faux dans la pause, où ces boutons ne font rien. */
function lireRaccourcis(veut, compte) {
  const t = performance.now();
  for (const r of RACCOURCIS) {
    const tenu = veut.delete(r), bouton = nomBouton(lesTouches()[r][0]);
    if (tenu && !compte) appuis[r] = Infinity;
    else if (tenu && !appuis[r]) appuis[r] = t;
    else if (tenu && t - appuis[r] > 500) { appuis[r] = Infinity; if (r === 'sauver') sauverVite(); else remettreInstant('vite'); }
    else if (!tenu && appuis[r]) {
      if (appuis[r] !== Infinity) dire(r === 'sauver' ? dit(`Tiens ${bouton} pour sauver`, `Hold ${bouton} to save`) : dit(`Tiens ${bouton} pour charger`, `Hold ${bouton} to load`));
      appuis[r] = 0;
    }
  }
}
function sauverVite() { dire(boite.ecrire(nomEtat('vite'), enTexte(jeu.etat())) ? dit('C’est sauvé !', 'Saved!') : dit('Pas assez de place sur le téléphone', 'Not enough room on the phone')); }

/* ---- Tant que le bouton est tenu : rembobiner (une minute au plus, 36 Mo), ou avancer quatre fois plus vite ---- */
const film = [], PAS = 1000 / 3, LONGUEUR = 180;            // un instant tous les tiers de seconde
let filme = 0, recule = false, filmDe = '';
function lireVitesse(veut, compte) {
  const presse = veut.delete('avancer') && compte && !recule;
  if (!jeu) { veut.delete('reculer'); return; }
  if (filmDe !== version) { film.length = 0; filmDe = version; }          // (autre langue, autre version : ces instants ne valent plus)
  if (presse) dire('>>');
  jeu.presser(presse ? 4 : 1);
  const tenu = veut.delete('reculer') && compte, t = performance.now();
  if (tenu) {
    if (!recule) { recule = true; filme = 0; jeu.arreter(); }
    if (t - filme < 50) return;                             // (environ sept fois la vitesse du jeu)
    filme = t;
    const e = film.pop();
    if (e) { jeu.remettre(e); jeu.image(); jeu.montrer(); }
    dire(e ? '<<' : dit('Pas plus loin', 'No further'));
  } else if (recule) { recule = false; filme = t; if (compte) jeu.jouer(); }
  else if (jeu.marche && t - filme >= PAS) { filme = t; film.push(jeu.etat()); if (film.length > LONGUEUR) film.shift(); }
}

/* ---- La page : une case par action ; on la choisit, puis on appuie sur le bouton voulu ---- */
let attente = null;                                         // { action, tenus, fin } : la page attend un bouton
function montrerBoutons() {
  for (const l of document.querySelectorAll('#lignes button')) {
    const ici = !!attente && attente.action === l.dataset.action;
    l.classList.toggle('sur', ici);
    l.querySelector('span').textContent = ici ? dit('Appuie…', 'Press…') : lesTouches()[l.dataset.action].map(nomBouton).join(' · ');
  }
  $('#boutonszero').disabled = !reglages.boutons;
}
function oublierAttente() { if (attente) { attente = null; montrerBoutons(); } }
/** Appelé à chaque lecture de la manette. Vrai : la page a pris l'appui pour elle, il ne fait rien d'autre. */
function ecouter(tenus) {
  if (!attente) return false;
  if (performance.now() > attente.fin) { oublierAttente(); return false; }
  // l’appui qui a choisi la case doit d'abord se relâcher
  attente.tenus = new Set([...tenus].filter(i => !attente.tenus || attente.tenus.has(i)));
  const i = [...tenus].find(n => !attente.tenus.has(n));
  if (i === undefined) return true;
  const { action } = attente;
  attente = null;
  if (CROIX[i]) montrerBoutons(); else { donner(action, i); montrerBoutons(); }     // (la croix : on renonce)
  return true;
}
// (chargé avant appli.js : pas encore de $ ici)
for (const l of document.querySelectorAll('#lignes button'))
  l.onclick = () => { const deja = attente && attente.action === l.dataset.action; attente = deja ? null : { action: l.dataset.action, tenus: null, fin: performance.now() + 6000 }; montrerBoutons(); };
document.querySelector('#echange').onclick = () => { attente = null; const t = lesTouches(); garderBoutons(Object.assign({}, t, { A: t.B, B: t.A })); };
document.querySelector('#boutonszero').onclick = () => { attente = null; garderBoutons(null); };
