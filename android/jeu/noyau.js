/* Le jeu tourne ici : binjgb (l'émulateur), l'image et le son. Rien ne touche à l'écran tactile. */
'use strict';
const IMAGES_S = 4194304 / 70224;                 // 59,73 images par seconde sur la console
const NOUVELLE_IMAGE = 1, SON_PRET = 2;

class Noyau {
  static async ouvrir(rom, toile) {
    const M = await Binjgb();
    return new Noyau(M, rom, toile);
  }

  constructor(M, rom, toile) {
    this.M = M;
    this.rom = rom;
    this.rendu = new Rendu(toile);
    this.son = new Son();
    this.marche = false;
    this.pileChange = false;
    this.naitre();
    this.vite = 1;                                // l'avance rapide : tant de fois la vitesse du jeu, sans le son
    this.dernier = 0; this.reste = 0; this.moyenne = 1000 / 60;
    const tour = t => { requestAnimationFrame(tour); this.tour(t); };
    requestAnimationFrame(tour);
  }

  /** La mémoire de l'émulateur : à redemander à chaque fois, elle change de place quand elle grandit. */
  vue(adresse, taille) { return new Uint8Array(this.M.HEAPU8.buffer, adresse, taille); }

  /** Allumer la console (courbe 0 : les couleurs pures, voir rendu.js). */
  naitre() {
    const M = this.M;
    if (this.e) { M._emulator_delete(this.e); M._joypad_delete(this.touches); }
    const copie = M._malloc(this.rom.length);     // une copie neuve : l'émulateur l'efface en s'éteignant
    this.vue(copie, this.rom.length).set(this.rom);
    this.e = M._emulator_new_simple(copie, this.rom.length, this.son.debit, Son.MORCEAU, 0);
    if (!this.e) throw new Error('ROM refusée');
    this.touches = M._joypad_new();
    M._emulator_set_default_joypad_callback(this.e, this.touches);
  }

  touche(nom, appuyee) { this.M['_set_joyp_' + nom](this.e, appuyee ? 1 : 0); }

  /** Avancer d'une image de jeu. */
  image() {
    const M = this.M, e = this.e;
    for (;;) {
      const v = M._emulator_run_until_f64(e, M._emulator_get_ticks_f64(e) + 140448);
      if (v & SON_PRET && this.vite === 1) this.son.pousser(this.vue(M._get_audio_buffer_ptr(e), Son.MORCEAU * 2));
      if (v & NOUVELLE_IMAGE) break;
    }
    if (M._emulator_was_ext_ram_updated(e)) this.pileChange = true;
  }

  montrer() {
    this.rendu.montrer(this.vue(this.M._get_frame_buffer_ptr(this.e), 160 * 144 * 4));
  }

  /** À chaque rafraîchissement du téléphone. Sur un écran 60 ou 120 Hz, une image de jeu pour un ou
      deux rafraîchissements, sans saut (le jeu va alors 0,5 % plus vite) ; sinon, à l'horloge. */
  tour(t) {
    const dt = t - this.dernier;
    this.dernier = t;
    if (!this.marche || dt <= 0 || dt > 250) { this.reste = 0; return; }
    if (dt < 40) this.moyenne += (dt - this.moyenne) * 0.02;
    const hz = 1000 / this.moyenne, n = Math.max(1, Math.round(hz / IMAGES_S));
    const cale = Math.abs(hz / n / IMAGES_S - 1) < 0.015;
    this.reste += dt / 1000 * (cale ? hz / n : IMAGES_S) * this.vite;
    let faites = 0;
    while (this.reste >= (cale ? 0.8 : 1) && faites < 4 * this.vite) { this.image(); this.reste--; faites++; }
    if (faites === 4 * this.vite) this.reste = 0;
    if (faites) this.montrer();
  }

  jouer() { this.marche = true; this.dernier = performance.now(); this.son.reprendre(); }
  /** L'avance rapide (1 : la vitesse normale). */
  presser(fois) { if (fois === this.vite) return; this.vite = fois; this.son.apres = 0; }
  arreter() { this.marche = false; this.son.couper(); }

  fichier(creer, faire) {
    const M = this.M, f = M[creer](this.e);
    const r = faire(f, this.vue(M._get_file_data_ptr(f), M._get_file_data_size(f)));
    M._file_data_delete(f); M._free(f);             // les deux : sinon la mémoire se remplit à chaque sauvegarde
    return r;
  }

  /** L'instant exact (save state). */
  etat() { return this.fichier('_state_file_data_new', (f, v) => { this.M._emulator_write_state(this.e, f); return v.slice(); }); }
  remettre(etat) {
    return this.fichier('_state_file_data_new', (f, v) => {
      if (v.length !== etat.length) return false;
      v.set(raviver(etat.slice()));
      return this.M._emulator_read_state(this.e, f) === 0;
    });
  }

  /** La pile de la cartouche (les parties sauvées dans le jeu). */
  pile() { return this.fichier('_ext_ram_file_data_new', (f, v) => { this.M._emulator_write_ext_ram(this.e, f); return v.slice(); }); }
  remettrePile(pile) {
    return this.fichier('_ext_ram_file_data_new', (f, v) => {
      if (v.length !== pile.length) return false;
      v.set(pile);
      return this.M._emulator_read_ext_ram(this.e, f) === 0;
    });
  }
}

/** Le son : les morceaux de l'émulateur mis bout à bout. La vitesse de lecture s'ajuste d'un rien pour
    garder toujours la même avance (ni trou, ni retard qui grandit). */
class Son {
  constructor() {
    this.ctx = new AudioContext({ latencyHint: 'interactive' });
    this.debit = this.ctx.sampleRate;
    this.gain = this.ctx.createGain();
    this.gain.connect(this.ctx.destination);
    this.apres = 0;                               // le prochain échantillon à jouer, compté depuis l'ouverture
    this.phase = 0; this.g = 0; this.d = 0;       // où en est la relecture, et le dernier échantillon lu
    this.continu = [0, 0];                        // le niveau de repos de chaque côté, à retirer
    this.trous = 0; this.lisse = 0;
    this.marge = Son.AVANCE;                      // grandit si le téléphone peine à suivre
  }

  muet(oui) { this.gain.gain.value = oui ? 0 : 1; }
  couper() { this.ctx.suspend(); }
  reprendre() { this.apres = 0; this.ctx.resume(); }
  get avance() { return this.apres / this.debit - this.ctx.currentTime; }

  pousser(brut) {
    if (this.ctx.state !== 'running') return;
    let avance = this.avance;
    if (avance < 0.005) {
      if (this.apres && this.trous++) this.marge = Math.min(0.16, this.marge + 0.015);
      this.apres = Math.ceil((this.ctx.currentTime + this.marge) * this.debit); avance = this.lisse = this.marge;
    }
    if (avance > 0.35) return;
    this.lisse += (avance - this.lisse) * 0.01;    // (l'horloge du son avance par à-coups : on suit sa moyenne)
    const pas = 1 + Math.max(-0.008, Math.min(0.008, (this.lisse - this.marge) * 0.1));
    const n = brut.length / 2, taille = Math.floor((n - this.phase - 1e-9) / pas) + 1;
    const b = this.ctx.createBuffer(2, taille, this.debit), G = b.getChannelData(0), D = b.getChannelData(1), c = this.continu;
    let p = this.phase;
    for (let i = 0; i < taille; i++, p += pas) {
      const k = Math.min(n - 1, Math.floor(p)), f = p - k;
      const g = (k ? brut[2 * k - 2] : this.g) * (1 - f) + brut[2 * k] * f;
      const d = (k ? brut[2 * k - 1] : this.d) * (1 - f) + brut[2 * k + 1] * f;
      c[0] += (g - c[0]) * 0.0006; c[1] += (d - c[1]) * 0.0006;
      G[i] = (g - c[0]) / 170; D[i] = (d - c[1]) / 170;
    }
    this.phase = p - n; this.g = brut[2 * n - 2]; this.d = brut[2 * n - 1];
    const s = this.ctx.createBufferSource();
    s.buffer = b; s.connect(this.gain); s.start(this.apres / this.debit);
    this.apres += taille;
  }
}
Son.MORCEAU = 512;
Son.AVANCE = 0.06;
