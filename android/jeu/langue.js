'use strict';
/* L'appli parle la langue du téléphone : français, sinon anglais.
   Dans la page, data-en porte l'anglais ; dans le code, dit('français', 'English'). */
const enFrancais = /^fr/i.test(navigator.language || '');
const dit = (fr, en) => enFrancais ? fr : en;
if (!enFrancais) {
  document.documentElement.lang = 'en';
  document.querySelectorAll('[data-en]').forEach(e => { e.innerHTML = e.dataset.en; });
  document.querySelectorAll('[data-en-label]').forEach(e => { e.setAttribute('aria-label', e.dataset.enLabel); });
}
