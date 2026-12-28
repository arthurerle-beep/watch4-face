# Doppia Alba

Quadrante per Samsung Galaxy Watch4 (Wear OS 5 o successivo), in Watch Face Format.
L'APK pronto si scarica dalla pagina **Releases**.

Ora, battito, passi e batteria sono letti dall'orologio: il telefono non viene usato.

## Installazione da Windows

1. Scarica `doppia-alba.apk` da Releases e i
   [platform-tools di Android](https://developer.android.com/tools/releases/platform-tools), poi estrai lo zip.
2. Sull'orologio: Impostazioni > Info sull'orologio > Informazioni software, tocca 7 volte *Versione software*.
3. Impostazioni > Opzioni sviluppatore: attiva *Debug ADB* e *Debug wireless* (stessa rete Wi-Fi del PC).
4. In *Debug wireless* tocca *Associa nuovo dispositivo*. Dal PC, nella cartella dei platform-tools:

```
adb pair IP:PORTA_ASSOCIAZIONE
adb connect IP:PORTA
adb install -r doppia-alba.apk
```

La porta di `connect` e' quella mostrata nella schermata principale di *Debug wireless*, diversa da quella di `pair`.

5. Tieni premuto sul quadrante attuale, scorri fino in fondo, *Aggiungi quadrante* e scegli **Doppia Alba**.
6. Alla fine disattiva *Debug wireless*.

## Modificare il quadrante

- `tools/genera.py` crea immagini, animazioni e font; `tools/quadrante.py` scrive `watchface.xml`.
- Ogni push su `main` compila e pubblica un nuovo APK. Il ramo `quadrante` lo prova anche su un emulatore Wear OS 6
  e salva schermate e video nel ramo `prova`.
- `tools/firma-personale.jks` e' una chiave per uso personale, pubblica: non usarla per il Play Store.
