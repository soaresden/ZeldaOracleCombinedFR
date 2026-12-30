'use strict';
/* Les menus de l'appli : la langue du téléphone (français, sinon anglais), ou celle du bouton 🇬🇧/🇫🇷 (sb.lang).
   Dans la page, data-en porte l'anglais ; dans le code, dit('français', 'English').
   La langue du jeu, elle, se choisit dans le jeu (menu Start, page Options). */
let enFrancais = /^fr/i.test(localStorage.getItem('sb.lang') || navigator.language || '');
const dit = (fr, en) => enFrancais ? fr : en;

/** La page dans la langue choisie ; le français de chaque texte est gardé pour y revenir. */
function traduire() {
  document.documentElement.lang = dit('fr', 'en');
  for (const e of document.querySelectorAll('[data-en]')) { if (!('fr' in e.dataset)) e.dataset.fr = e.innerHTML; e.innerHTML = dit(e.dataset.fr, e.dataset.en); }
  for (const e of document.querySelectorAll('[data-en-label]')) { if (!('frLabel' in e.dataset)) e.dataset.frLabel = e.getAttribute('aria-label'); e.setAttribute('aria-label', dit(e.dataset.frLabel, e.dataset.enLabel)); }
  for (const e of document.querySelectorAll('.drapeau')) e.textContent = dit('🇬🇧 EN', '🇫🇷 FR');
}
traduire();
