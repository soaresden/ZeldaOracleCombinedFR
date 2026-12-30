/* Les options (options.json, le même fichier que la page web). Tout tient dans l'écran : d'abord les familles, puis
   une famille avec son image. La langue et la barre d'état, elles, se choisissent dans le jeu. */
'use strict';
let catalogue = null;                                       // { version, manifeste, options } : ceux de l'appli, ou de la mise à jour (maj.js)
let config = { options: {} }, choisie = null, famille = null;

function lireConfig() {
  try { const c = enJson(relire('config')); config = { options: c.options }; return true; } catch (e) { return false; }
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
  const f = $('#familles');
  f.textContent = '';
  $('#note').textContent = jeu ? dit('Langue et barre d’état : dans le jeu, Start, puis Select jusqu’à la page Options.', 'Language and status bar: in the game, Start, then Select up to the Options page.')
    : dit('Tout se change quand tu veux. La langue se choisit juste après, dans le jeu.', 'You can change all this at any time. The language comes next, in the game.');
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
      if (o !== choisie) volet = 0;
      choisie = o; montrerFamille();
      const encore = $(`#liste [data-id=${o.id}]`); if (encore) encore.focus({ preventScroll: true });
    };
    liste.append(b);
  }
  couperListe();
  montrerApercu();
}

/** Tout petit écran : la liste en pages, pour laisser de la place à l'image et au texte. */
function couperListe() {
  const liste = $('#liste'), tous = [...liste.children], ici = tous.findIndex(b => b.dataset.id === choisie.id);
  const tient = () => $('#apercu').clientHeight >= 112 && liste.scrollHeight <= liste.clientHeight + 1;
  $('#vue').hidden = $('#texte').hidden = $('#tour').hidden = true;
  if (!liste.clientHeight || tient()) return;
  const suite = document.createElement('button');
  suite.className = 'plusieurs'; suite.innerHTML = '<span></span><i></i>';
  suite.firstChild.textContent = dit('Autres options', 'More options');
  liste.append(suite);
  for (let n = tous.length - 1; n > 0; n--) {
    const page = Math.floor(ici / n), pages = Math.ceil(tous.length / n);
    tous.forEach((b, k) => { b.hidden = Math.floor(k / n) !== page; });
    suite.lastChild.textContent = (page + 1) + '/' + pages;
    suite.onclick = () => tous[(page + 1) % pages * n].click();
    if (tient()) break;
  }
}

/** Petit écran : si l'image et le texte ne tiennent pas ensemble, le texte d'abord (en plusieurs pages s'il est long),
    puis l'image, avec un bouton pour passer au suivant. Rien ne défile. */
let volet = 0;
function tenir() {
  const im = $('#vue'), texte = $('#texte'), tour = $('#tour'), boiteVue = $('#apercu'), image = !im.hidden && !!im.getAttribute('src');
  tour.hidden = true; texte.hidden = false; boiteVue.classList.remove('court');
  const haut = boiteVue.clientHeight;
  if (!haut || haut - texte.offsetHeight >= (image ? 88 : 0)) return;
  tour.hidden = false; im.hidden = true; boiteVue.classList.add('court');
  const volets = enPages(texte, haut - tour.offsetHeight - 8), n = volets.length;
  if (image) volets.push(null);
  volet %= volets.length;
  texte.replaceChildren(...volets[volet] || []);
  texte.hidden = !volets[volet]; im.hidden = !texte.hidden;
  boiteVue.classList.toggle('court', im.hidden);
  tour.hidden = volets.length < 2;
  tour.textContent = !im.hidden ? dit('Lire le texte', 'Read the text') : image && volet === n - 1 ? dit('Voir l’image', 'See the picture') : dit('Suite', 'Next') + ' ' + (volet + 1) + '/' + n;
}
/** Le texte en pages d'une hauteur donnée ; un paragraphe trop long est coupé entre deux mots. */
function enPages(texte, haut) {
  const reste = [...texte.children], pages = [];
  while (reste.length) {
    texte.replaceChildren();
    while (reste.length) {
      const e = reste[0];
      texte.append(e);
      if (texte.offsetHeight <= haut) { reste.shift(); continue; }
      if (texte.children.length > 2) { e.remove(); break; }
      const mots = e.textContent.split(' '), suite = e.cloneNode();
      let n = mots.length;
      while (n > 1 && texte.offsetHeight > haut) e.textContent = mots.slice(0, --n).join(' ');
      suite.textContent = mots.slice(n).join(' ');
      if (suite.textContent) reste[0] = suite; else reste.shift();
      break;
    }
    pages.push([...texte.children]);
  }
  return pages;
}
document.querySelector('#tour').onclick = () => { volet++; montrerApercu(); };

function montrerApercu() {
  const o = choisie, v = valeur(o), c = o.choices && choix(o), im = $('#vue');
  const nom = c ? c.preview : o.preview && ((v ? o.preview.on : o.preview.off) || o.preview.off);
  const porte = lesOptions().find(x => x.id === 'doors_place');
  im.hidden = !nom;
  im.onerror = () => { im.hidden = true; };                 // (une option arrivée avec une mise à jour : pas d'image)
  if (nom) im.src = 'previews/' + nom.replace('{lang}', dit('fr', 'en')).replace('{place}', porte ? valeur(porte) : 0);
  $('#texte').innerHTML = '<h3></h3>' + (c ? enHtml(dit(o.frDesc, o.enDesc)) + enHtml(dit(c.frDesc, c.enDesc)) : enHtml(dit(o.frDesc, o.enDesc)));
  $('#texte h3').textContent = c ? dit(c.fr, c.en) : v ? dit('Activé', 'On') : dit('Coupé', 'Off');
  $('#texte h3').className = c || v ? 'oui' : 'non';
  tenir();
}
