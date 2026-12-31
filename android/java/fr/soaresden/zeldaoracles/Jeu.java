package fr.soaresden.zeldaoracles;

import android.app.Activity;
import android.content.ClipData;
import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.graphics.Rect;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.DocumentsContract;
import android.util.Base64;
import android.view.HapticFeedbackConstants;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.*;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.Collections;

/** Zelda Oracles : le jeu tourne dans une page embarquée (android/jeu). Ici, seulement ce que la page ne
    sait pas faire : le plein écran, ranger les sauvegardes, le petit « tic » sous le doigt, le bouton Retour. */
public class Jeu extends Activity {
    static final String HOTE = "appassets.androidplatform.net", BASE = "https://" + HOTE + "/";
    /** Les mises à jour : la page web du jeu, et ses patchs. L'appli ne va nulle part ailleurs. */
    static final String PAGE = "https://soaresden.github.io/ZeldaOracleCombinedFR/";
    static final int FICHIER = 1, EXPORT = 2;
    WebView web;
    ValueCallback<Uri[]> choix;
    byte[] aExporter;

    @Override protected void onCreate(Bundle etat) {
        super.onCreate(etat);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 30) getWindow().setDecorFitsSystemWindows(false);   // la page va jusqu'aux bords, même à côté de l'appareil photo (d'office depuis Android 15)
        if ((getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0) WebView.setWebContentsDebuggingEnabled(true);   // (version d'essai)
        web = new WebView(this);
        web.setBackgroundColor(0xFF2A1450);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setHapticFeedbackEnabled(true);
        setContentView(web);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(true);           // le fichier que la personne choisit elle-même (ses deux jeux, une sauvegarde)
        s.setTextZoom(100);
        web.addJavascriptInterface(new Pont(), "Oracles");

        web.setWebViewClient(new WebViewClient() {
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                if (!HOTE.equals(u.getHost())) return null;
                String p = u.getPath() == null || u.getPath().length() < 2 ? "index.html" : u.getPath().substring(1);
                if (p.startsWith("maj/")) return telecharger(p.substring(4));
                try {
                    String t = type(p);
                    return new WebResourceResponse(t, t.startsWith("text/") ? "utf-8" : null, getAssets().open("jeu/" + p));
                } catch (IOException e) {
                    return new WebResourceResponse("text/plain", "utf-8", 404, "Absent", Collections.<String, String>emptyMap(), null);
                }
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !HOTE.equals(r.getUrl().getHost()); }
            /** La page a été tuée (mémoire du téléphone) : on la rouvre, elle reprend à l'instant gardé. */
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { recreate(); return true; }
        });

        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (choix != null) choix.onReceiveValue(null);
                choix = cb;
                Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*")
                    .putExtra(Intent.EXTRA_ALLOW_MULTIPLE, p.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE)
                    .putExtra(DocumentsContract.EXTRA_INITIAL_URI, DocumentsContract.buildDocumentUri("com.android.externalstorage.documents", "primary:Download"));   // (ouvrir dans Téléchargements)
                try { startActivityForResult(i, FICHIER); } catch (Exception e) { choix = null; return false; }
                return true;
            }
        });

        if (Build.VERSION.SDK_INT >= 29)         // glisser depuis le bord ne doit pas quitter le jeu : la croix est là. La page fait elle-même ce « Retour »-là (appli.js)
            web.addOnLayoutChangeListener(new View.OnLayoutChangeListener() {
                @Override public void onLayoutChange(View v, int g, int h, int d, int b, int a, int c, int e, int f) {
                    v.setSystemGestureExclusionRects(Collections.singletonList(new Rect(0, 0, d - g, b - h)));
                }
            });
        if (Build.VERSION.SDK_INT >= 33)
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, new android.window.OnBackInvokedCallback() {
                @Override public void onBackInvoked() { retour(); }
            });
        web.loadUrl(BASE + "index.html");
        web.requestFocus();
    }

    /** maj/manifest.json, maj/options.json, maj/zoc.bps : ce qu'il y a sur la page web. (Appelé hors du fil de
        l'écran : on a le droit d'attendre le réseau. La page vérifie tout avant de s'en servir.) */
    static WebResourceResponse telecharger(String quoi) {
        String u = quoi.equals("options.json") ? PAGE + quoi : quoi.equals("manifest.json") || quoi.equals("zoc.bps") ? PAGE + "patches/" + quoi : null;
        try {
            if (u == null) throw new IOException(quoi);
            HttpURLConnection c = (HttpURLConnection) new URL(u).openConnection();
            c.setConnectTimeout(10000);
            c.setReadTimeout(15000);
            c.setUseCaches(false);
            c.setRequestProperty("User-Agent", "ZeldaOracles");       // (sinon, le modèle du téléphone)
            if (c.getResponseCode() != 200) { c.disconnect(); throw new IOException(quoi); }
            return new WebResourceResponse("application/octet-stream", null, c.getInputStream());
        } catch (Exception e) {
            return new WebResourceResponse("text/plain", "utf-8", 404, "Absent", Collections.<String, String>emptyMap(), null);
        }
    }

    static String type(String p) {
        switch (p.substring(p.lastIndexOf('.') + 1)) {
            case "html": return "text/html";
            case "css": return "text/css";
            case "js": return "text/javascript";
            case "png": return "image/png";
            case "wasm": return "application/wasm";
            case "ttf": return "font/ttf";
            default: return "application/octet-stream";
        }
    }

    /** Ce que la page peut demander. Les noms viennent d'elle seule, mais on vérifie quand même. */
    class Pont {
        File fichier(String nom) { return nom != null && nom.matches("[a-z0-9-]{1,40}") ? new File(getFilesDir(), nom + ".dat") : null; }

        /** D'abord à côté, puis à la place de l'ancien : une coupure ne laisse jamais une moitié de sauvegarde. */
        @JavascriptInterface public synchronized boolean ecrire(String nom, String texte) {
            File f = fichier(nom);
            if (f == null || texte == null) return false;
            File neuf = new File(f.getPath() + ".neuf");
            try (FileOutputStream s = new FileOutputStream(neuf)) {
                s.write(Base64.decode(texte, Base64.DEFAULT));
                s.getFD().sync();
            } catch (Exception e) { neuf.delete(); return false; }
            return neuf.renameTo(f);
        }

        @JavascriptInterface public synchronized String lire(String nom) {
            File f = fichier(nom);
            if (f == null || !f.exists()) return null;
            try (InputStream s = new FileInputStream(f)) {
                ByteArrayOutputStream o = new ByteArrayOutputStream((int) f.length());
                byte[] b = new byte[65536];
                for (int n; (n = s.read(b)) > 0; ) o.write(b, 0, n);
                return Base64.encodeToString(o.toByteArray(), Base64.NO_WRAP);
            } catch (Exception e) { return null; }
        }

        @JavascriptInterface public void tic() {
            runOnUiThread(new Runnable() { @Override public void run() { web.performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP); } });
        }

        /** Une vraie touche Entrée : la page n'ouvre un fichier que sur une touche ou un doigt, et une manette n'en est pas. */
        @JavascriptInterface public void entree() {
            runOnUiThread(new Runnable() { @Override public void run() { for (int a : new int[]{KeyEvent.ACTION_DOWN, KeyEvent.ACTION_UP}) web.dispatchKeyEvent(new KeyEvent(a, KeyEvent.KEYCODE_ENTER)); } });
        }

        /** Donner un fichier à la personne : elle choisit où le ranger. */
        @JavascriptInterface public void exporter(final String nom, final String texte) {
            runOnUiThread(new Runnable() { @Override public void run() {
                try {
                    aExporter = Base64.decode(texte, Base64.DEFAULT);
                    startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                        .setType("application/octet-stream").putExtra(Intent.EXTRA_TITLE, nom), EXPORT);
                } catch (Exception e) { ecrit(false); }
            } });
        }

        /** Mettre l'appli de côté (Retour, quand la pause est déjà ouverte). */
        @JavascriptInterface public void bas() { runOnUiThread(new Runnable() { @Override public void run() { moveTaskToBack(true); } }); }
    }

    void pleinEcran() {
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController c = getWindow().getInsetsController();
            if (c == null) return;
            c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
            c.hide(WindowInsets.Type.systemBars());
        } else {
            getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        }
    }

    /** La page ne voit que les manettes qui ont un stick, et seulement après leur premier appui. Les boutons lui sont donc
        dits ici, avec les mêmes numéros qu'une manette du navigateur ; elle ne garde que ceux qu'elle n'a pas vus
        elle-même. La croix d'une manette sans stick arrive toute seule, comme les flèches d'un clavier. */
    static final int[] BOUTONS = {KeyEvent.KEYCODE_BUTTON_A, KeyEvent.KEYCODE_BUTTON_B, KeyEvent.KEYCODE_BUTTON_X, KeyEvent.KEYCODE_BUTTON_Y,
        KeyEvent.KEYCODE_BUTTON_L1, KeyEvent.KEYCODE_BUTTON_R1, KeyEvent.KEYCODE_BUTTON_L2, KeyEvent.KEYCODE_BUTTON_R2,
        KeyEvent.KEYCODE_BUTTON_SELECT, KeyEvent.KEYCODE_BUTTON_START, KeyEvent.KEYCODE_BUTTON_THUMBL, KeyEvent.KEYCODE_BUTTON_THUMBR,
        0, 0, 0, 0, KeyEvent.KEYCODE_BUTTON_MODE};
    /** Une manette, ou l'autre moitié d'une manette : ses touches « Retour » et « Accueil » sont parfois un appareil à
        part, de la même marque et du même modèle. Un clavier complet n'en est une que s'il a un stick. */
    static boolean manette(InputDevice d) {
        if (d == null) return false;
        for (int n : InputDevice.getDeviceIds()) {
            InputDevice m = InputDevice.getDevice(n);
            if (m != null && (m.getId() == d.getId() || d.getVendorId() != 0 && modele(m).equals(modele(d)))
                && (m.supportsSource(InputDevice.SOURCE_JOYSTICK) || m.supportsSource(InputDevice.SOURCE_GAMEPAD) && m.getKeyboardType() != InputDevice.KEYBOARD_TYPE_ALPHABETIC)) return true;
        }
        return false;
    }
    static String modele(InputDevice d) { return d.getVendorId() + ":" + d.getProductId(); }
    /** Le « Retour » d'une manette est son bouton Select : beaucoup de manettes pour Android n'en ont pas d'autre. Sauf
        si elle a déjà montré un vrai Select, ou si elle fait partie d'une console : c'est alors le Retour d'Android. */
    boolean retourEstSelect(InputDevice d) {
        return !getPreferences(MODE_PRIVATE).getBoolean(modele(d), false) && (Build.VERSION.SDK_INT < 29 || d.isExternal());
    }
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        InputDevice d = e.getDevice();
        boolean appui = e.getAction() == KeyEvent.ACTION_DOWN;
        if (e.getKeyCode() == KeyEvent.KEYCODE_BUTTON_SELECT && appui && d != null) getPreferences(MODE_PRIVATE).edit().putBoolean(modele(d), true).apply();
        // un bouton que personne n'a pris, Android le double d'une autre touche : A d'une Entrée, B d'un Retour. (La croix, on la garde.)
        if ((e.getFlags() & KeyEvent.FLAG_FALLBACK) != 0 && (e.getKeyCode() < KeyEvent.KEYCODE_DPAD_UP || e.getKeyCode() > KeyEvent.KEYCODE_DPAD_RIGHT) && manette(d)) return true;
        if (e.getKeyCode() == KeyEvent.KEYCODE_BACK && manette(d) && retourEstSelect(d)) {
            if (e.getRepeatCount() == 0) web.evaluateJavascript("window.retourManette && retourManette(" + appui + ")", null);
            return true;
        }
        boolean stick = d != null && d.supportsSource(InputDevice.SOURCE_JOYSTICK);
        for (int i = 0; i < BOUTONS.length; i++)
            if (BOUTONS[i] != 0 && BOUTONS[i] == e.getKeyCode()) {
                if (e.getRepeatCount() == 0) web.evaluateJavascript("window.bouton && bouton(" + i + "," + appui + "," + stick + ")", null);
                if (!stick) return true;
            }
        return super.dispatchKeyEvent(e);
    }

    void retour() { web.evaluateJavascript("window.retour && retour()", null); }
    @Override public void onBackPressed() { retour(); }
    @Override public void onWindowFocusChanged(boolean oui) { super.onWindowFocusChanged(oui); if (oui) pleinEcran(); }

    @Override protected void onActivityResult(int code, int res, Intent d) {
        if (code == EXPORT) {
            byte[] o = aExporter;
            aExporter = null;
            if (res != RESULT_OK || d == null || d.getData() == null || o == null) return;
            try (OutputStream s = getContentResolver().openOutputStream(d.getData(), "wt")) { s.write(o); ecrit(true); } catch (Exception e) { ecrit(false); }
        }
        if (code != FICHIER || choix == null) return;
        Uri[] r = null;
        ClipData c = d == null ? null : d.getClipData();       // (plusieurs fichiers choisis d'un coup)
        if (res == RESULT_OK && c != null) { r = new Uri[c.getItemCount()]; for (int i = 0; i < r.length; i++) r[i] = c.getItemAt(i).getUri(); }
        else if (res == RESULT_OK && d != null && d.getData() != null) r = new Uri[]{d.getData()};
        choix.onReceiveValue(r);
        choix = null;
    }
    void ecrit(boolean oui) { web.evaluateJavascript("window.exporte && exporte(" + oui + ")", null); }

    /** On garde l'instant présent avant de laisser la place, puis la page s'arrête. */
    @Override protected void onPause() {
        super.onPause();
        web.evaluateJavascript("window.partir && partir()", new ValueCallback<String>() {
            @Override public void onReceiveValue(String r) { if (!devant) web.onPause(); }
        });
        devant = false;
    }
    boolean devant;
    @Override protected void onResume() {
        super.onResume();
        devant = true;
        web.onResume();
        web.evaluateJavascript("window.revenir && revenir()", null);
    }
    @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }
}
