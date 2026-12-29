/* La langue du jeu et les options (options.json, le même fichier que la page web). Tout tient dans l'écran :
   d'abord les familles, puis une famille avec son image. */
'use strict';
const LANGUES = [['en', 'English'], ['fr', 'Français'], ['de', 'Deutsch'], ['it', 'Italiano'], ['es', 'Español']];
let catalogue = null;                                       // { version, manifeste, options } : ceux de l'appli, ou de la mise à jour (maj.js)
let config = { langue: 'en', options: {} }, choisie = null, famille = null;

function lireConfig() {
  const tel = (localStorage.getItem('sb.lang') || navigator.language || 'en').slice(0, 2).toLowerCase();
  config.langue = LANGUES.some(l => l[0] === tel) ? tel : 'en';
  try { const c = enJson(relire('config')); config = { langue: c.langue, options: c.options }; return true; } catch (e) { return false; }
}
const garderConfig = () => boite.ecrire('config', enTexte(new TextEncoder().encode(JSON.stringify(config))));

const lesOptions = () => catalogue.options.options;
const parDefaut = o => o.choices ? Number(o.default) : !!o.default;
function valeur(o) {
  const v = o.id in config.options ? config.options[o.id] : parDefaut(o);
  return o.choices && !o.choices.some(c => c.value === v) ? parDefaut(o) : v;
}
/** Une option qui dépend d'une autre (« if ») : sert-elle à quelque chose avec ce qui est choisi ? */
const utile = o => !o.if || Object.keys(o.if).every(id => { const p = lesOptions().find(x => x.id === id); return !p || o.if[id].includes(Number(valeur(p))); });
const choix = o => o.choices.find(c => c.value === valeur(o));

/** Texte -> paragraphes ; « - » : une puce, « > » : la source, en petit (comme la page). */
function enHtml(s) {
  const net = t => t.replace(/[&<]/g, c => c === '&' ? '&amp;' : '&lt;').replace(/&lt;(\/?b|br)>/g, '<$1>');
  return (s || '').split('\n').filter(l => l && !l.startsWith('> ')).map(l => l.startsWith('- ') ? '<p class="puce">' + net(l.slice(2)) + '</p>' : '<p>' + net(l) + '</p>').join('');
}

function montrerFamilles() {
  const l = $('#langues'), f = $('#familles');
  l.textContent = ''; f.textContent = '';
  for (const [id, nom] of LANGUES) {
    const b = document.createElement('button');
    b.textContent = nom; b.classList.toggle('choisi', config.langue === id); b.setAttribute('aria-pressed', config.langue === id);
    b.onclick = () => { config.langue = id; montrerFamilles(); };
    l.append(b);
  }
  const repart = jeu && JSON.parse(avantOptions).langue !== config.langue;
  $('#note').textContent = repart ? dit('Changer de langue fait repartir le jeu de l’écran titre : ta partie est-elle enregistrée dans le jeu ?', 'Another language restarts the game from the title screen: is your game saved inside the game?')
    : dit('Tout se change quand tu veux, ta partie reste.', 'You can change all this at any time, your game stays.');
  for (const g of catalogue.options.groups) {
    const liste = lesOptions().filter(o => o.group === g.id && !o.choices && utile(o)), b = document.createElement('button');
    if (!lesOptions().some(o => o.group === g.id)) continue;
    b.innerHTML = '<span></span><i></i>';
    b.firstChild.textContent = dit(g.fr, g.en);
    b.lastChild.textContent = liste.filter(valeur).length + '/' + liste.length;
    b.onclick = () => { famille = g; choisie = lesOptions().find(o => o.group === g.id); page('famille'); montrerFamille(); };
    f.append(b);
  }
}

function montrerFamille() {
  $('#fam-titre').textContent = dit(famille.fr, famille.en);
  const liste = $('#liste');
  liste.textContent = '';
  for (const o of lesOptions().filter(x => x.group === famille.id && utile(x))) {
    const b = document.createElement('button'), v = valeur(o);
    b.dataset.id = o.id;
    b.innerHTML = '<span></span><i></i>';
    b.firstChild.textContent = dit(o.fr, o.en);
    if (o.choices) { b.className = 'plusieurs'; b.lastChild.textContent = dit(choix(o).fr, choix(o).en); }
    else { b.lastChild.className = v ? 'oui' : 'non'; b.setAttribute('role', 'switch'); b.setAttribute('aria-checked', v); }
    b.classList.toggle('vue', o === choisie);
    // le premier appui montre l'option, le deuxième la change (une case se change tout de suite sur son bouton)
    b.onclick = e => {
      if (o === choisie || e.target === b.lastChild) {
        if (o.choices) { const k = o.choices.indexOf(choix(o)); config.options[o.id] = o.choices[(k + 1) % o.choices.length].value; }
        else config.options[o.id] = !v;
      }
      if (o !== choisie) voirImage = false;
      choisie = o; montrerFamille();
      const encore = $(`#liste [data-id=${o.id}]`); if (encore) encore.focus({ preventScroll: true });
    };
    liste.append(b);
  }
  montrerApercu();
}

/** Petit écran et long texte : l'image et le texte ne tiennent pas ensemble, alors l'un ou l'autre, avec un bouton. */
let voirImage = false;
function tenir() {
  const im = $('#vue'), texte = $('#texte'), tour = $('#tour'), boiteVue = $('#apercu');
  tour.hidden = true; texte.hidden = false; boiteVue.classList.remove('court');
  if (im.hidden || !im.getAttribute('src') || !boiteVue.offsetHeight || boiteVue.offsetHeight - texte.offsetHeight >= 88) return;
  tour.hidden = false; boiteVue.classList.toggle('court', !voirImage);
  im.hidden = !voirImage; texte.hidden = voirImage;
  tour.textContent = voirImage ? dit('Lire le texte', 'Read the text') : dit('Voir l’image', 'See the picture');
}
document.querySelector('#tour').onclick = () => { voirImage = !voirImage; montrerApercu(); };

function montrerApercu() {
  const o = choisie, v = valeur(o), c = o.choices && choix(o), im = $('#vue');
  const nom = c ? c.preview : o.preview && ((v ? o.preview.on : o.preview.off) || o.preview.off);
  const porte = lesOptions().find(x => x.id === 'doors_place');
  im.hidden = !nom;
  im.onerror = () => { im.hidden = true; };                 // (une option arrivée avec une mise à jour : pas d'image)
  if (nom) im.src = 'previews/' + nom.replace('{lang}', config.langue).replace('{place}', porte ? valeur(porte) : 0);
  $('#texte').innerHTML = '<h3></h3>' + (c ? enHtml(dit(o.frDesc, o.enDesc)) + enHtml(dit(c.frDesc, c.enDesc)) : enHtml(dit(o.frDesc, o.enDesc)));
  $('#texte h3').textContent = c ? dit(c.fr, c.en) : v ? dit('Activé', 'On') : dit('Coupé', 'Off');
  $('#texte h3').className = c || v ? 'oui' : 'non';
  tenir();
}
