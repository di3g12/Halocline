#!/usr/bin/env python3
"""Halocline translations. English text is the key; add a language as a new column.
   i18n.py en|it|es|fr|de  switch language     i18n.py apply  refresh bar and lock screen
   i18n.py get "Text %s" value"""
import locale, os, re, subprocess, sys
from pathlib import Path

CONF = Path.home() / ".config"
LANG_FILE = CONF / "halocline" / "lang"
LOCALES = {"en": ("en_GB.UTF-8", "en_US.UTF-8", "C"), "it": ("it_IT.UTF-8",),
           "es": ("es_ES.UTF-8",), "fr": ("fr_FR.UTF-8",), "de": ("de_DE.UTF-8",)}

IT = {
 # panels
 "Home": "Home", "System": "Sistema", "Audio": "Audio", "Display": "Schermo", "Network": "Rete",
 "Bluetooth": "Bluetooth", "Memory": "Memoria", "Resources": "Risorse", "Speakers": "Altoparlanti",
 "Microphone": "Microfono", "Mute": "Muto", "Unmute": "Riattiva", "Brightness": "Luminosità", "Look": "Aspetto",
 "Change wallpaper": "Cambia sfondo", "Game mode on / off": "Modalità gioco sì / no", "Caffeine": "Caffeina",
 "NetworkManager (nmcli) isn't installed.": "NetworkManager (nmcli) non è installato.",
 "Turn Wi-Fi off": "Spegni Wi-Fi", "Turn Wi-Fi on": "Accendi Wi-Fi", "Turn off": "Spegni", "Turn on": "Accendi",
 "Install it with: sudo pacman -S bluez bluez-utils\nThen: sudo systemctl enable --now bluetooth":
 "Installalo con: sudo pacman -S bluez bluez-utils\nPoi: sudo systemctl enable --now bluetooth",
 "Notifications": "Notifiche", "Notification": "Notifica", "No notifications": "Nessuna notifica",
 "Clear all": "Cancella tutto", "Nothing playing": "Nessun brano", "Load": "Carico", "down": "giù", "up": "su",
 # launcher
 "Recent": "Recenti", "All": "Tutte", "Categories": "Categorie", "Search applications...": "Cerca applicazioni...",
 "Internet": "Internet", "Games": "Giochi", "Development": "Sviluppo", "Media": "Multimedia", "Graphics": "Grafica",
 "Office": "Ufficio", "Settings": "Impostazioni", "Tools": "Strumenti",
 # tray
 "Timer and options": "Timer e opzioni", "Screenshot": "Schermata", "Record": "Registra", "With blur": "Con blur",
 "No blur": "Senza blur", "Area": "Area", "Screen": "Schermo", "Stop recording": "Ferma registrazione",
 "Record screen": "Registra schermo", "Normal power saving": "Risparmio energetico normale",
 # caffeine
 "Stay on for": "Resta attiva per", "Until I stop it": "Finché non la fermo", "15 min": "15 min",
 "30 min": "30 min", "1 hour": "1 ora", "2 hours": "2 ore", "4 hours": "4 ore", "Custom": "Personalizzato",
 "minutes (custom)": "minuti (personalizzato)", "Remember after restart": "Ricorda dopo il riavvio",
 "Off": "Spenta", "On, %d:%02d:%02d left": "Attiva, restano %d:%02d:%02d",
 "On, until you turn it off": "Attiva finché non la spegni", "Apply new time": "Applica nuovo tempo",
 "Caffeine ON": "Caffeina attiva", "Until you turn it off": "Finché non la spegni", "Until %s": "Fino alle %s",
 "Caffeine failed": "Errore caffeina", "Could not block sleep": "Impossibile bloccare la sospensione",
 "Caffeine OFF": "Caffeina spenta", "Auto-lock and sleep are back": "Blocco automatico e sospensione riattivati",
 "The time is up": "Tempo scaduto", "Caffeine still ON": "Caffeina ancora attiva",
 "Remembered from before": "Ricordata da prima", "Caffeine ON until %s": "Caffeina attiva fino alle %s",
 "Caffeine ON until turned off": "Caffeina attiva finché non la spegni", "Caffeine off": "Caffeina spenta",
 # autoclicker
 "Mouse button": "Tasto del mouse", "Left": "Sinistro", "Middle": "Centrale", "Right": "Destro",
 "Clicks per second": "Clic al secondo", "Start / stop key": "Tasto avvio / arresto",
 "Start (3 s)": "Avvia (3 s)", "Stop": "Ferma", "Autoclicker": "Autoclicker",
 "Autoclicker stopped": "Autoclicker fermato", "Autoclicker failed": "Errore autoclicker",
 "ydotoold could not start (log out and in once)": "ydotoold non parte (esci e rientra una volta)",
 "Autoclicker starts in %s s": "L'autoclicker parte tra %s s", "Move the mouse into place": "Posiziona il mouse",
 "Autoclicker running - click to stop": "Autoclicker attivo - clicca per fermarlo",
 # clipboard, picker, power
 "Clipboard": "Appunti", "Delete all": "Elimina tutto", "Nothing copied yet": "Ancora niente di copiato",
 "(picture)": "(immagine)", "Image": "Immagine", "Color": "Colore", "Link": "Link", "Email": "Email",
 "Path": "Percorso", "Text": "Testo", "Colour copied": "Colore copiato", "Color picker": "Contagocce",
 "Shut down": "Spegni", "Sleep": "Sospendi", "Restart": "Riavvia", "Log out": "Esci", "Lock": "Blocca",
 # scripts
 "Game mode ON": "Modalità gioco attiva", "Game mode OFF": "Modalità gioco spenta",
 "Recording started": "Registrazione avviata", "Recording started (no blur)": "Registrazione avviata (senza blur)",
 "Recording saved and copied": "Registrazione salvata e copiata", "Recording failed": "Registrazione fallita",
 "No video was written": "Nessun video salvato",
 # bar and lock screen
 "muted": "muto", "Offline": "Non connesso", "Enter password": "Inserisci password", "Wrong password": "Password errata",
}
# Spanish|French|German, one line per entry of IT, in the same order
_ROWS = r"""Inicio|Accueil|Start
Sistema|Système|System
Audio|Audio|Audio
Pantalla|Écran|Anzeige
Red|Réseau|Netzwerk
Bluetooth|Bluetooth|Bluetooth
Memoria|Mémoire|Speicher
Recursos|Ressources|Ressourcen
Altavoces|Haut-parleurs|Lautsprecher
Micrófono|Microphone|Mikrofon
Silenciar|Couper le son|Stumm
Activar sonido|Réactiver le son|Ton an
Brillo|Luminosité|Helligkeit
Apariencia|Apparence|Aussehen
Cambiar fondo|Changer le fond d’écran|Hintergrund ändern
Modo juego sí / no|Mode jeu oui / non|Spielmodus an / aus
Cafeína|Caféine|Koffein
NetworkManager (nmcli) no está instalado.|NetworkManager (nmcli) n’est pas installé.|NetworkManager (nmcli) ist nicht installiert.
Apagar Wi-Fi|Désactiver le Wi-Fi|WLAN ausschalten
Encender Wi-Fi|Activer le Wi-Fi|WLAN einschalten
Apagar|Désactiver|Ausschalten
Encender|Activer|Einschalten
Instálalo con: sudo pacman -S bluez bluez-utils\nDespués: sudo systemctl enable --now bluetooth|Installez-le avec : sudo pacman -S bluez bluez-utils\nPuis : sudo systemctl enable --now bluetooth|Installieren mit: sudo pacman -S bluez bluez-utils\nDann: sudo systemctl enable --now bluetooth
Notificaciones|Notifications|Benachrichtigungen
Notificación|Notification|Benachrichtigung
No hay notificaciones|Aucune notification|Keine Benachrichtigungen
Borrar todo|Tout effacer|Alle löschen
Nada en reproducción|Aucune lecture|Nichts wird abgespielt
Carga|Charge|Last
bajada|reçu|runter
subida|envoi|hoch
Recientes|Récentes|Zuletzt
Todas|Toutes|Alle
Categorías|Catégories|Kategorien
Buscar aplicaciones...|Rechercher des applications...|Anwendungen suchen...
Internet|Internet|Internet
Juegos|Jeux|Spiele
Desarrollo|Développement|Entwicklung
Multimedia|Multimédia|Medien
Gráficos|Graphisme|Grafik
Oficina|Bureautique|Büro
Ajustes|Réglages|Einstellungen
Herramientas|Outils|Werkzeuge
Temporizador y opciones|Minuteur et options|Timer und Optionen
Captura|Capture|Bildschirmfoto
Grabar|Enregistrer|Aufnehmen
Con desenfoque|Avec flou|Mit Unschärfe
Sin desenfoque|Sans flou|Ohne Unschärfe
Área|Zone|Bereich
Pantalla|Écran|Bildschirm
Detener grabación|Arrêter l’enregistrement|Aufnahme stoppen
Grabar pantalla|Enregistrer l’écran|Bildschirm aufnehmen
Ahorro de energía normal|Économie d’énergie normale|Normales Energiesparen
Mantener activa durante|Rester actif pendant|Aktiv bleiben für
Hasta que la detenga|Jusqu’à l’arrêt manuel|Bis ich es stoppe
15 min|15 min|15 Min.
30 min|30 min|30 Min.
1 hora|1 heure|1 Stunde
2 horas|2 heures|2 Stunden
4 horas|4 heures|4 Stunden
Otro|Autre|Eigene
minutos (otro)|minutes (autre)|Minuten (eigene)
Recordar tras reiniciar|Mémoriser après redémarrage|Nach Neustart merken
Desactivada|Désactivée|Aus
Activa, quedan %d:%02d:%02d|Active, reste %d:%02d:%02d|An, noch %d:%02d:%02d
Activa hasta que la apagues|Active jusqu’à désactivation|An, bis du es ausschaltest
Aplicar nuevo tiempo|Appliquer la durée|Neue Zeit anwenden
Cafeína activada|Caféine activée|Koffein an
Hasta que la apagues|Jusqu’à désactivation|Bis du es ausschaltest
Hasta las %s|Jusqu’à %s|Bis %s
Error de cafeína|Échec de la caféine|Koffein fehlgeschlagen
No se pudo bloquear la suspensión|Impossible de bloquer la mise en veille|Ruhezustand konnte nicht blockiert werden
Cafeína desactivada|Caféine désactivée|Koffein aus
Bloqueo automático y suspensión reactivados|Verrouillage et veille réactivés|Sperre und Ruhezustand wieder aktiv
Se acabó el tiempo|Le temps est écoulé|Die Zeit ist um
Cafeína sigue activada|Caféine toujours activée|Koffein noch an
Recordada de antes|Mémorisée auparavant|Von vorher gemerkt
Cafeína activa hasta las %s|Caféine active jusqu’à %s|Koffein an bis %s
Cafeína activa hasta que la apagues|Caféine active jusqu’à désactivation|Koffein an, bis du es ausschaltest
Cafeína desactivada|Caféine désactivée|Koffein aus
Botón del ratón|Bouton de souris|Maustaste
Izquierdo|Gauche|Links
Central|Milieu|Mitte
Derecho|Droit|Rechts
Clics por segundo|Clics par seconde|Klicks pro Sekunde
Tecla de inicio / parada|Touche marche / arrêt|Start-/Stopp-Taste
Iniciar (3 s)|Démarrer (3 s)|Start (3 s)
Detener|Arrêter|Stopp
Autoclicker|Autoclicker|Autoklicker
Autoclicker detenido|Autoclicker arrêté|Autoklicker gestoppt
Error del autoclicker|Échec de l’autoclicker|Autoklicker fehlgeschlagen
ydotoold no se pudo iniciar (cierra sesión y vuelve a entrar)|ydotoold n’a pas démarré (reconnectez-vous une fois)|ydotoold startet nicht (einmal ab- und anmelden)
El autoclicker empieza en %s s|L’autoclicker démarre dans %s s|Autoklicker startet in %s s
Coloca el ratón en su sitio|Placez la souris|Maus positionieren
Autoclicker activo - clic para detener|Autoclicker actif - cliquer pour arrêter|Autoklicker läuft - zum Stoppen klicken
Portapapeles|Presse-papiers|Zwischenablage
Borrar todo|Tout supprimer|Alles löschen
Aún no has copiado nada|Rien de copié|Noch nichts kopiert
(imagen)|(image)|(Bild)
Imagen|Image|Bild
Color|Couleur|Farbe
Enlace|Lien|Link
Correo|E-mail|E-Mail
Ruta|Chemin|Pfad
Texto|Texte|Text
Color copiado|Couleur copiée|Farbe kopiert
Selector de color|Pipette|Farbwähler
Apagar|Éteindre|Herunterfahren
Suspender|Veille|Ruhezustand
Reiniciar|Redémarrer|Neu starten
Cerrar sesión|Déconnexion|Abmelden
Bloquear|Verrouiller|Sperren
Modo juego activado|Mode jeu activé|Spielmodus an
Modo juego desactivado|Mode jeu désactivé|Spielmodus aus
Grabación iniciada|Enregistrement lancé|Aufnahme gestartet
Grabación iniciada (sin desenfoque)|Enregistrement lancé (sans flou)|Aufnahme gestartet (ohne Unschärfe)
Grabación guardada y copiada|Enregistrement sauvegardé et copié|Aufnahme gespeichert und kopiert
Error de grabación|Échec de l’enregistrement|Aufnahme fehlgeschlagen
No se escribió ningún vídeo|Aucune vidéo écrite|Kein Video gespeichert
silencio|muet|stumm
Sin conexión|Hors ligne|Offline
Introduce la contraseña|Saisissez le mot de passe|Passwort eingeben
Contraseña incorrecta|Mot de passe incorrect|Falsches Passwort""".split("\n")
assert len(_ROWS) == len(IT), "translation rows out of step"
ES, FR, DE = ({k: r.split("|")[n].replace("\\n", "\n") for k, r in zip(IT, _ROWS)} for n in range(3))
for _key, _es, _fr, _de, _it in [("Hi, %s","Hola, %s","Salut, %s","Hallo, %s","Ciao, %s"), ("Recording cancelled","Grabación cancelada","Enregistrement annulé","Aufnahme abgebrochen","Registrazione annullata"), ("No images in","No hay imágenes en","Aucune image dans","Keine Bilder in","Nessuna immagine in"), ("Pause","Pausar","Pause","Pausieren","Pausa"), ("Resume","Reanudar","Reprendre","Fortsetzen","Riprendi"), ("Search...","Buscar...","Rechercher...","Suchen...","Cerca..."), ('No images in ~/Immagini/Wallpapers', 'No hay imágenes en ~/Immagini/Wallpapers', 'Aucune image dans ~/Immagini/Wallpapers', 'Keine Bilder in ~/Immagini/Wallpapers', 'Nessuna immagine in ~/Immagini/Wallpapers'), ('Language', 'Idioma', 'Langue', 'Sprache', 'Lingua')]:
    IT[_key], ES[_key], FR[_key], DE[_key] = _it, _es, _fr, _de
# tray tooltips: English, Spanish, French, German, Italian
for _key, _es, _fr, _de, _it in [
    ("Play / pause", "Reproducir / pausa", "Lecture / pause", "Wiedergabe / Pause", "Riproduci / pausa"),
    ("Previous", "Anterior", "Précédent", "Zurück", "Precedente"),
    ("Next", "Siguiente", "Suivant", "Weiter", "Successivo"),
    ("Speakers: click to mute, scroll for volume", "Altavoces: clic para silenciar, rueda para el volumen",
     "Haut-parleurs : clic pour couper, molette pour le volume",
     "Lautsprecher: Klick für stumm, Scrollen für Lautstärke", "Altoparlanti: clic per silenziare, rotella per il volume"),
    ("Microphone mute", "Silenciar micrófono", "Couper le micro", "Mikrofon stummschalten", "Silenzia microfono"),
    ("Do not disturb", "No molestar", "Ne pas déranger", "Nicht stören", "Non disturbare"),
    ("Hyprland settings (HyprMod)", "Ajustes de Hyprland (HyprMod)", "Réglages de Hyprland (HyprMod)",
     "Hyprland-Einstellungen (HyprMod)", "Impostazioni di Hyprland (HyprMod)"),
    ("Power", "Energía", "Alimentation", "Ein/Aus", "Alimentazione")]:
    IT[_key], ES[_key], FR[_key], DE[_key] = _it, _es, _fr, _de
# keybind cheat sheet
for _key, _es, _fr, _de, _it in [
    ('Keybind cheat sheet', 'Atajos de teclado', 'Raccourcis clavier', 'Tastenkürzel', 'Scorciatoie da tastiera'),
    ('Search keybinds...', 'Buscar atajos...', 'Rechercher un raccourci...', 'Kürzel suchen...', 'Cerca scorciatoie...'),
    ('yours', 'tuyo', 'perso', 'eigene', 'tua'),
    ('App launcher', 'Lanzador de aplicaciones', 'Lanceur d’applications', 'App-Starter', 'Avvio applicazioni'),
    ('Wallpaper picker', 'Selector de fondo', 'Choix du fond d’écran', 'Hintergrundauswahl', 'Scelta sfondo'),
    ('Window list', 'Lista de ventanas', 'Liste des fenêtres', 'Fensterliste', 'Elenco finestre'),
    ('Power panel', 'Panel de apagado', 'Menu d’extinction', 'Energiemenü', 'Pannello di spegnimento'),
    ('Clipboard history', 'Historial del portapapeles', 'Historique du presse-papiers', 'Zwischenablage-Verlauf', 'Cronologia appunti'),
    ('System panel', 'Panel del sistema', 'Panneau système', 'Systemleiste', 'Pannello di sistema'),
    ('Screenshot: screen, no blur', 'Captura: pantalla, sin desenfoque', 'Capture : écran, sans flou', 'Bildschirmfoto: Bildschirm, ohne Unschärfe', 'Schermata: schermo, senza blur'),
    ('Screenshot: area, no blur', 'Captura: área, sin desenfoque', 'Capture : zone, sans flou', 'Bildschirmfoto: Bereich, ohne Unschärfe', 'Schermata: area, senza blur'),
    ('Screenshot: screen', 'Captura: pantalla', 'Capture : écran', 'Bildschirmfoto: Bildschirm', 'Schermata: schermo'),
    ('Screenshot: area', 'Captura: área', 'Capture : zone', 'Bildschirmfoto: Bereich', 'Schermata: area'),
    ('Record screen, no blur / stop', 'Grabar pantalla, sin desenfoque / parar', 'Enregistrer l’écran, sans flou / arrêter', 'Bildschirm aufnehmen, ohne Unschärfe / Stopp', 'Registra schermo, senza blur / ferma'),
    ('Record area, no blur / stop', 'Grabar área, sin desenfoque / parar', 'Enregistrer une zone, sans flou / arrêter', 'Bereich aufnehmen, ohne Unschärfe / Stopp', 'Registra area, senza blur / ferma'),
    ('Record area / stop', 'Grabar área / parar', 'Enregistrer une zone / arrêter', 'Bereich aufnehmen / Stopp', 'Registra area / ferma'),
    ('Record screen / stop', 'Grabar pantalla / parar', 'Enregistrer l’écran / arrêter', 'Bildschirm aufnehmen / Stopp', 'Registra schermo / ferma'),
    ('Volume up', 'Subir volumen', 'Monter le volume', 'Lauter', 'Alza volume'),
    ('Volume down', 'Bajar volumen', 'Baisser le volume', 'Leiser', 'Abbassa volume'),
    ('Mute speakers', 'Silenciar altavoces', 'Couper le son', 'Ton stummschalten', 'Silenzia altoparlanti'),
    ('Brightness up', 'Más brillo', 'Augmenter la luminosité', 'Heller', 'Aumenta luminosità'),
    ('Brightness down', 'Menos brillo', 'Baisser la luminosité', 'Dunkler', 'Riduci luminosità'),
    ('Game mode', 'Modo juego', 'Mode jeu', 'Spielmodus', 'Modalità gioco'),
    ('Lock screen', 'Bloquear pantalla', 'Verrouiller l’écran', 'Bildschirm sperren', 'Blocca schermo'),
    ('Color picker', 'Selector de color', 'Pipette', 'Farbwähler', 'Contagocce'),
    ('Autoclicker on / off', 'Autoclicker sí / no', 'Autoclicker activer / désactiver', 'Autoklicker ein / aus', 'Autoclicker on / off'),
    ('Terminal', 'Terminal', 'Terminal', 'Terminal', 'Terminale'),
    ('File manager', 'Gestor de archivos', 'Gestionnaire de fichiers', 'Dateimanager', 'File manager'),
    ('Move focus left', 'Foco a la izquierda', 'Focus à gauche', 'Fokus nach links', 'Focus a sinistra'),
    ('Move focus right', 'Foco a la derecha', 'Focus à droite', 'Fokus nach rechts', 'Focus a destra'),
    ('Move focus up', 'Foco arriba', 'Focus en haut', 'Fokus nach oben', 'Focus in alto'),
    ('Move focus down', 'Foco abajo', 'Focus en bas', 'Fokus nach unten', 'Focus in basso'),
    ('Close window', 'Cerrar ventana', 'Fermer la fenêtre', 'Fenster schließen', 'Chiudi finestra'),
    ('Floating / tiled', 'Flotante / mosaico', 'Flottante / pavée', 'Schwebend / gekachelt', 'Mobile / affiancata'),
    ('Fullscreen', 'Pantalla completa', 'Plein écran', 'Vollbild', 'Schermo intero'),
    ('Move window (drag)', 'Mover ventana (arrastrar)', 'Déplacer la fenêtre (glisser)', 'Fenster verschieben (ziehen)', 'Sposta finestra (trascina)'),
    ('Resize window (drag)', 'Cambiar tamaño (arrastrar)', 'Redimensionner (glisser)', 'Fenstergröße ändern (ziehen)', 'Ridimensiona finestra (trascina)'),
    ('Log out', 'Cerrar sesión', 'Se déconnecter', 'Abmelden', 'Esci dalla sessione'),
    ('Next desktop', 'Escritorio siguiente', 'Bureau suivant', 'Nächster Desktop', 'Desktop successivo'),
    ('Previous desktop', 'Escritorio anterior', 'Bureau précédent', 'Vorheriger Desktop', 'Desktop precedente'),
    ('Go to desktop %s', 'Ir al escritorio %s', 'Aller au bureau %s', 'Zu Desktop %s', 'Vai al desktop %s'),
    ('Move window to desktop %s', 'Mover ventana al escritorio %s', 'Envoyer la fenêtre au bureau %s', 'Fenster auf Desktop %s verschieben', 'Sposta finestra sul desktop %s'),
    ('Open settings', 'Abrir ajustes', 'Ouvrir les réglages', 'Einstellungen öffnen', 'Apri impostazioni'),
    ('Light theme turned on', 'Tema claro activado', 'Thème clair activé', 'Helles Design aktiviert', 'Tema chiaro attivato'),
    ('This wallpaper is very bright, so your apps are now light. You can turn this off in Settings > Display (SUPER+A). Click here to go there.', 'Este fondo es muy claro, así que tus apps ahora son claras. Puedes desactivarlo en Ajustes > Pantalla (SUPER+A). Haz clic aquí para ir.', 'Ce fond est très clair, vos applis sont donc claires. Désactivable dans Réglages > Écran (SUPER+A). Cliquez ici pour y aller.', 'Dieses Hintergrundbild ist sehr hell, daher sind deine Apps jetzt hell. Abschaltbar unter Einstellungen > Anzeige (SUPER+A). Hier klicken.', 'Questo sfondo è molto chiaro, quindi ora le app sono chiare. Puoi disattivarlo in Impostazioni > Schermo (SUPER+A). Clicca qui per andarci.'),
    ('Automatic theme', 'Tema automático', 'Thème automatique', 'Automatisches Design', 'Tema automatico'),
    ('Light theme on bright wallpapers', 'Tema claro con fondos claros', 'Thème clair si fond clair', 'Hell bei hellem Hintergrund', 'Tema chiaro con sfondi chiari'),
    ('Apps turn light while the wallpaper is mostly white, then go back.', 'Las apps se aclaran con un fondo casi blanco y luego vuelven.', 'Les applis s’éclaircissent avec un fond presque blanc, puis reviennent.', 'Apps werden bei fast weißem Hintergrund hell und dann wieder wie vorher.', 'Le app diventano chiare con uno sfondo quasi bianco, poi tornano come prima.'),
    ('Night dimming', 'Atenuación nocturna', 'Atténuation de nuit', 'Nachtdimmen', 'Attenuazione notturna'),
    ('Dim the screen late at night', 'Bajar el brillo tarde por la noche', 'Baisser l’écran tard le soir', 'Bildschirm spät nachts dimmen', 'Abbassa la luminosità a tarda sera'),
    ('From', 'Desde', 'À partir de', 'Ab', 'Dalle'),
    ('Lower brightness to %s%%', 'Bajar el brillo al %s%%', 'Baisser la luminosité à %s%%', 'Helligkeit senken auf %s%%', 'Abbassa la luminosità al %s%%'),
    ('If the screen is brighter than this. Once per night.', 'Si la pantalla brilla más que esto. Una vez por noche.', 'Si l’écran est plus lumineux que cela. Une fois par nuit.', 'Wenn der Bildschirm heller ist als das. Einmal pro Nacht.', 'Se lo schermo è più luminoso di così. Una volta per notte.'),
    ("It's late!", '¡Es tarde!', 'Il est tard !', 'Es ist spät!', 'È tardi!'),
    ("I turned the brightness down to %s%% so you don't get flashbanged! You can turn this off in Settings > Display (SUPER+A). Click here to go there.", 'He bajado el brillo al %s%% para que no te deslumbre. Puedes desactivarlo en Ajustes > Pantalla (SUPER+A). Haz clic aquí para ir.', 'J’ai baissé la luminosité à %s%% pour ne pas vous éblouir. Désactivable dans Réglages > Écran (SUPER+A). Cliquez ici pour y aller.', 'Helligkeit auf %s%% gesenkt, damit es dich nicht blendet. Abschaltbar unter Einstellungen > Anzeige (SUPER+A). Hier klicken.', 'Ho abbassato la luminosità al %s%% per non abbagliarti. Puoi disattivarlo in Impostazioni > Schermo (SUPER+A). Clicca qui per andarci.'),
]:
    IT.setdefault(_key, _it); ES.setdefault(_key, _es); FR.setdefault(_key, _fr); DE.setdefault(_key, _de)
TABLES = {"en": {}, "it": IT, "es": ES, "fr": FR, "de": DE}
NAMES = {"en": "English", "it": "Italiano", "es": "Español", "fr": "Français", "de": "Deutsch"}

def lang():
    try:
        chosen = LANG_FILE.read_text().strip()
    except OSError:
        chosen = (os.environ.get("LANG") or "en")[:2]
    return chosen if chosen in TABLES else "en"

def t(text, *args):
    text = TABLES[lang()].get(text, text)
    return text % args if args else text

def app_language():
    """Make app names/descriptions follow the language. Returns an undo function,
       so launched programs keep the system's own settings."""
    old = os.environ.get("LANGUAGE")
    os.environ["LANGUAGE"] = lang()
    def undo():
        if old is None:
            os.environ.pop("LANGUAGE", None)
        else:
            os.environ["LANGUAGE"] = old
    return undo

def time_language():
    """Month and day names. Call after importing Gtk."""
    for name in LOCALES[lang()]:
        try:
            return locale.setlocale(locale.LC_TIME, name)
        except locale.Error:
            pass

def apply():
    """Translate the fixed text in the bar and lock screen."""
    try:   # the bar is generated, so just write it again
        from theme import write_waybar_config
        write_waybar_config()
    except OSError as error:
        print("Bar not translated:", error)
    lock = CONF / "hypr" / "hyprlock.conf"
    try:
        s = lock.read_text()
        s = re.sub(r'(placeholder_text = <span[^>]*>).*?(</span>)', lambda m: m[1] + t("Enter password") + m[2], s)
        s = re.sub(r'fail_text = .*', "fail_text = " + t("Wrong password"), s)
        s = re.sub(r'text = cmd\[update:60000\] .*', f'text = cmd[update:60000] LC_TIME={time_language() or "C"} date +"%A, %d %B"', s)
        lock.write_text(s)
    except OSError as error:
        print("Lock screen not translated:", error)

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "get":
        print(t(*sys.argv[2:]))
    elif what in TABLES or what == "apply":
        if what != "apply":
            LANG_FILE.parent.mkdir(parents=True, exist_ok=True)
            LANG_FILE.write_text(what + "\n")
        apply()
        subprocess.run("pkill -x waybar; sleep 0.5; setsid -f waybar >/dev/null 2>&1", shell=True)
    else:
        sys.exit("Use: i18n.py " + " | ".join(TABLES) + " | apply | get TEXT")
