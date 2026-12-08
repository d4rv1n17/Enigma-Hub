"""Shared visual tokens and localized workspace controls."""
COPY = {
    "save_failed": ("Could not save your preferences. Changes are active for this session only. Check free space and access to your profile folder.", "Не удалось сохранить настройки. Изменения действуют только в текущем сеансе. Проверьте свободное место и доступ к папке профиля.", "Preferințele nu au putut fi salvate. Modificările sunt valabile doar în această sesiune. Verifică spațiul și permisiunile.", "Einstellungen konnten nicht gespeichert werden. Änderungen gelten nur für diese Sitzung. Speicherplatz und Profilzugriff prüfen.", "No se pudieron guardar los ajustes. Los cambios solo se aplican a esta sesión. Comprueba el espacio y los permisos.", "Impossible d’enregistrer les réglages. Les modifications restent actives pour cette session uniquement. Vérifiez l’espace et les droits d’accès."),
    "version_unknown": ("Could not determine the installed version. Reconnect the installed app or use its official installer.", "Не удалось определить установленную версию. Подключите приложение заново или используйте официальный установщик.", "Versiunea instalată nu a putut fi determinată. Reconectează aplicația.", "Installierte Version unbekannt. App erneut verbinden oder offiziellen Installer nutzen.", "No se pudo determinar la versión instalada. Vuelve a conectar la aplicación.", "Version installée inconnue. Reconnectez l’application ou utilisez l’installateur officiel."),
    "general": ("General", "Общие", "Generale", "Allgemein", "General", "Général"),
    "settings_intro": ("Your workspace, your preferences.", "Твоё пространство — твои настройки.", "Spațiul tău, preferințele tale.", "Dein Bereich, deine Einstellungen.", "Tu espacio, tus preferencias.", "Votre espace, vos préférences."),
    "motion_note": ("Smooth page transitions and artwork hover effects.", "Плавные переходы между страницами и эффекты иллюстраций.", "Tranziții line și efecte pentru ilustrații.", "Sanfte Seitenwechsel und Effekte für Grafiken.", "Transiciones suaves y efectos en ilustraciones.", "Transitions fluides et effets des illustrations."),
    "intro_note": ("Show the Enigma welcome screen when Hub starts.", "Показывать приветствие Enigma при запуске хаба.", "Afișează ecranul Enigma la pornire.", "Enigma-Begrüßung beim Start anzeigen.", "Mostrar la bienvenida de Enigma al iniciar.", "Afficher l’accueil Enigma au démarrage."),
    "product_updates_note": ("Check Cube and Disk releases when you open Hub.", "Проверять выпуски Cube и Disk при открытии хаба.", "Verifică versiunile Cube și Disk la pornire.", "Cube- und Disk-Versionen beim Start prüfen.", "Buscar versiones de Cube y Disk al abrir Hub.", "Vérifier les versions Cube et Disk au démarrage."),
    "hub_updates_note": ("Download verified Hub updates in the background. You choose when to restart.", "Скачивать проверенные обновления Hub в фоне. Когда перезапустить — решаешь ты.", "Descarcă actualizările verificate în fundal. Alegi când repornești.", "Geprüfte Hub-Updates im Hintergrund laden. Du bestimmst den Neustart.", "Descargar actualizaciones verificadas en segundo plano. Tú decides cuándo reiniciar.", "Télécharger les mises à jour vérifiées en arrière-plan. Vous choisissez le redémarrage."),
    "continue": ("Jump back in", "Продолжить работу", "Continuă de unde ai rămas", "Direkt weitermachen", "Continúa donde estabas", "Reprenez votre activité"),
    "preparing": ("Preparing download…", "Подготовка загрузки…", "Se pregătește descărcarea…", "Download wird vorbereitet…", "Preparando descarga…", "Préparation du téléchargement…"),
    "cancelling": ("Cancelling download…", "Отмена загрузки…", "Se anulează descărcarea…", "Download wird abgebrochen…", "Cancelando descarga…", "Annulation du téléchargement…"),
    "cancelled": ("Cancelled", "Отменено", "Anulat", "Abgebrochen", "Cancelado", "Annulé"),
    "remaining": ("Remaining", "Осталось", "Rămas", "Verbleibend", "Restante", "Restant"),
    "disk_space": ("Not enough free disk space for this download or installation.", "Недостаточно свободного места для загрузки или установки.", "Spațiu insuficient pentru descărcare sau instalare.", "Nicht genügend Speicherplatz für Download oder Installation.", "No hay espacio suficiente para descargar o instalar.", "Espace insuffisant pour le téléchargement ou l’installation."),
    "verify_note": ("Checks the main executable against the reference saved after installation through Hub. Other application files are not scanned.", "Сравнивает основной EXE с образцом, сохранённым после установки через Hub. Другие файлы приложения не сканируются.", "Compară executabilul cu referința salvată după instalarea prin Hub. Alte fișiere nu sunt scanate.", "Prüft die Programmdatei anhand der über Hub installierten Referenz. Andere Dateien werden nicht geprüft.", "Compara el ejecutable con la referencia instalada mediante Hub. No analiza otros archivos.", "Compare l’exécutable à la référence installée via Hub. Les autres fichiers ne sont pas analysés."),
    "connect": ("Build your library", "Собери свою библиотеку", "Creează-ți biblioteca", "Deine Bibliothek aufbauen", "Crea tu biblioteca", "Créez votre bibliothèque"),
    "search": ("Search your universe…", "Поиск в твоей вселенной…", "Caută în universul tău…", "Dein Universum durchsuchen…", "Busca en tu universo…", "Rechercher dans votre univers…"),
    "favorites": ("Favorites", "Избранное", "Favorite", "Favoriten", "Favoritos", "Favoris"),
    "all": ("All products", "Все продукты", "Toate produsele", "Alle Produkte", "Todos los productos", "Tous les produits"),
    "recent": ("Recently launched", "Недавние запуски", "Lansate recent", "Zuletzt gestartet", "Abiertos recientemente", "Lancements récents"),
    "name": ("Name A–Z", "Название А–Я", "Nume A–Z", "Name A–Z", "Nombre A–Z", "Nom A–Z"),
    "activity": ("Activity", "Активность", "Activitate", "Aktivität", "Actividad", "Activité"),
    "activity_empty": ("Your installs, updates and launches will appear here.", "Здесь появятся установки, обновления и запуски.", "Instalările, actualizările și lansările vor apărea aici.", "Installationen, Updates und Starts erscheinen hier.", "Aquí aparecerán instalaciones, actualizaciones y aperturas.", "Vos installations, mises à jour et lancements apparaîtront ici."),
    "locate": ("Locate installed app", "Подключить установленное", "Găsește aplicația instalată", "Installierte App finden", "Localizar aplicación instalada", "Localiser une application installée"),
    "open_folder": ("Open folder", "Открыть папку", "Deschide folderul", "Ordner öffnen", "Abrir carpeta", "Ouvrir le dossier"),
    "verify": ("Verify app file", "Проверить файл приложения", "Verifică fișierul aplicației", "App-Datei prüfen", "Verificar archivo", "Vérifier le fichier"),
    "verified": ("The main executable matches the verified installation baseline.", "Основной исполняемый файл совпадает с проверенной установленной копией.", "Executabilul corespunde copiei instalate verificate.", "Die Programmdatei entspricht der geprüften Installation.", "El ejecutable coincide con la instalación verificada.", "L’exécutable correspond à l’installation vérifiée."),
    "no_baseline": ("No verified baseline is available. Reinstall from the official release to establish one.", "Нет проверенного образца. Переустановите приложение из официального релиза, чтобы сохранить его.", "Nu există o copie verificată. Reinstalează din versiunea oficială.", "Keine geprüfte Referenz vorhanden. Bitte offiziell neu installieren.", "No hay referencia verificada. Reinstala desde la versión oficial.", "Aucune référence vérifiée. Réinstallez la version officielle."),
    "changed": ("The app file has changed. This may be an external update; reinstall from the official release to restore a verified copy.", "Файл изменился, возможно после внешнего обновления. Переустановка из официального релиза восстановит проверенную копию.", "Fișierul s-a schimbat. Reinstalează versiunea oficială.", "Die Datei wurde geändert. Bitte die offizielle Version neu installieren.", "El archivo cambió. Reinstala la versión oficial.", "Le fichier a changé. Réinstallez la version officielle."),
    "no_results": ("No matches. Try another search or filter.", "Ничего не найдено. Измените запрос или фильтр.", "Niciun rezultat. Schimbă căutarea sau filtrul.", "Keine Treffer. Suche oder Filter ändern.", "Sin resultados. Cambia la búsqueda o el filtro.", "Aucun résultat. Modifiez la recherche ou le filtre."),
    "read": ("Read release notes", "Читать об обновлении", "Citește noutățile", "Versionshinweise lesen", "Leer novedades", "Lire les nouveautés"),
    "diagnostics": ("Export diagnostics", "Сохранить диагностику", "Exportă diagnosticul", "Diagnose exportieren", "Exportar diagnóstico", "Exporter le diagnostic"),
    "diagnostics_note": ("Exports versions and recent operation results only. No local paths or game settings are included. Nothing is uploaded.", "Сохраняются версии и результаты последних операций. Пути и настройки игр не включаются. Ничего не отправляется.", "Exportă doar versiunile și rezultatele operațiunilor. Nu trimite date.", "Exportiert Versionen und Ergebnisse ohne lokale Pfade. Kein Upload.", "Exporta versiones y resultados sin rutas locales. No se envían datos.", "Exporte les versions et résultats sans chemins locaux. Aucun envoi."),
    "cache": ("Clear downloaded installers", "Очистить загрузки установщиков", "Șterge instalatoarele descărcate", "Geladene Installer löschen", "Borrar instaladores descargados", "Effacer les installateurs téléchargés"),
    "cache_note": ("Installed apps, preferences and news remain available.", "Приложения, настройки и новости сохранятся.", "Aplicațiile, setările și știrile rămân disponibile.", "Apps, Einstellungen und Nachrichten bleiben erhalten.", "Se conservan aplicaciones, ajustes y noticias.", "Les applications, réglages et actualités sont conservés."),
    "success": ("Completed", "Готово", "Finalizat", "Abgeschlossen", "Completado", "Terminé"),
    "failed": ("Failed", "Ошибка", "Eșuat", "Fehlgeschlagen", "Error", "Échec"),
    "launch": ("Launched", "Запущено", "Lansat", "Gestartet", "Abierto", "Lancé"),
    "install": ("Installed", "Установлено", "Instalat", "Installiert", "Instalado", "Installé"),
    "update": ("Updated", "Обновлено", "Actualizat", "Aktualisiert", "Actualizado", "Mis à jour"),
    "remove": ("Removed", "Удалено", "Eliminat", "Entfernt", "Eliminado", "Supprimé"),
    "intro_toggle": ("Startup intro", "Интро при запуске", "Intro la pornire", "Startanimation", "Intro al iniciar", "Introduction au démarrage"),
    "workspace": ("YOUR WORKSPACE", "ТВОЁ ПРОСТРАНСТВО", "SPAȚIUL TĂU", "DEIN BEREICH", "TU ESPACIO", "VOTRE ESPACE"),
    "quick": ("Made for your next session.", "Всё для следующего запуска.", "Pregătit pentru următoarea sesiune.", "Bereit für deine nächste Session.", "Todo para tu próxima sesión.", "Tout pour votre prochaine session."),
}

def copy(key, language):
    return COPY[key][("en", "ru", "ro", "de", "es", "fr").index(language)]

COPY['preview_intro'] = ('Preview intro', 'Посмотреть интро', 'Previzualizează intro', 'Intro ansehen', 'Ver introducción', 'Voir l’introduction')
COPY['quick_find'] = ('Search', 'Поиск', 'Caută', 'Suchen', 'Buscar', 'Rechercher')
COPY['about_nav'] = ('About', 'О приложении', 'Despre', 'Über', 'Acerca de', 'À propos')
COPY['about_intro'] = ('Your Enigma workspace.', 'Твоё пространство Enigma.', 'Spațiul tău Enigma.', 'Dein Enigma-Arbeitsbereich.', 'Tu espacio Enigma.', 'Votre espace Enigma.')
COPY['about_body'] = ('One place for Enigma apps and your games. Discover products, launch installed apps and keep your workspace up to date.', 'Одно место для приложений Enigma и твоих игр. Открывай продукты, запускай установленные приложения и управляй обновлениями.', 'Un singur loc pentru aplicațiile Enigma și jocurile tale. Descoperă produse, pornește aplicații și gestionează actualizările.', 'Ein Ort für Enigma-Apps und deine Spiele. Entdecke Produkte, starte installierte Apps und verwalte Updates.', 'Un lugar para las aplicaciones Enigma y tus juegos. Descubre productos, inicia aplicaciones y gestiona actualizaciones.', 'Un espace pour les applications Enigma et vos jeux. Découvrez les produits, lancez vos applications et gérez les mises à jour.')
COPY['ecosystem'] = ('The Enigma ecosystem', 'Экосистема Enigma', 'Ecosistemul Enigma', 'Das Enigma-Ökosystem', 'El ecosistema Enigma', 'L’écosystème Enigma')
COPY['project_source'] = ('Source code', 'Исходный код', 'Cod sursă', 'Quellcode', 'Código fuente', 'Code source')
COPY['release_history'] = ('Release history', 'История версий', 'Istoricul versiunilor', 'Versionsverlauf', 'Historial de versiones', 'Historique des versions')
COPY['components'] = ('Built with', 'Технологии', 'Tehnologii', 'Technologien', 'Tecnologías', 'Technologies')
COPY['store_managed'] = ('Microsoft Store manages installation, updates and repair for this edition. Use Windows Settings to move or uninstall an app.', 'В этой версии установкой, обновлениями и восстановлением управляет Microsoft Store. Перенос и удаление доступны в параметрах Windows.', 'Microsoft Store gestionează instalarea, actualizările și repararea. Mutarea și dezinstalarea sunt în setările Windows.', 'Microsoft Store verwaltet Installation, Updates und Reparatur. Verschieben und deinstallieren Sie Apps in den Windows-Einstellungen.', 'Microsoft Store gestiona la instalación, actualizaciones y reparación. Mueve o desinstala aplicaciones en Configuración de Windows.', 'Microsoft Store gère l’installation, les mises à jour et la réparation. Déplacez ou désinstallez les applications dans les paramètres Windows.')
COPY['windows_settings'] = ('Windows Settings', 'Параметры Windows', 'Setări Windows', 'Windows-Einstellungen', 'Configuración de Windows', 'Paramètres Windows')
COPY['store_updates'] = ('Open Microsoft Store', 'Открыть Microsoft Store', 'Deschide Microsoft Store', 'Microsoft Store öffnen', 'Abrir Microsoft Store', 'Ouvrir Microsoft Store')
COPY['store_intro'] = ('Your Enigma apps, together. Discover, install and update through Microsoft Store, then launch your workspace from Hub.', 'Все приложения Enigma вместе. Открывай продукты, устанавливай и обновляй через Microsoft Store, а запускай из Hub.', 'Aplicațiile Enigma împreună. Descoperă, instalează și actualizează prin Microsoft Store, apoi pornește-le din Hub.', 'Deine Enigma-Apps an einem Ort. Entdecken, installieren und aktualisieren über Microsoft Store, starten über Hub.', 'Tus aplicaciones Enigma juntas. Descubre, instala y actualiza desde Microsoft Store e inícialas desde Hub.', 'Vos applications Enigma réunies. Découvrez, installez et mettez à jour via Microsoft Store, puis lancez-les depuis Hub.')
COPY['offline_note'] = ('Installed apps work offline. Closing Hub does not stop your work. Updates are verified before installation.', 'Установленные приложения работают без интернета. Закрытие Hub не прерывает их работу. Обновления проверяются перед установкой.', 'Aplicațiile instalate funcționează offline. Închiderea Hub nu le oprește. Actualizările sunt verificate înainte de instalare.', 'Installierte Apps funktionieren offline. Das Schließen von Hub beendet sie nicht. Updates werden vor der Installation geprüft.', 'Las aplicaciones instaladas funcionan sin conexión. Cerrar Hub no las detiene. Las actualizaciones se verifican antes de instalarlas.', 'Les applications installées fonctionnent hors ligne. Fermer Hub ne les arrête pas. Les mises à jour sont vérifiées avant installation.')

PREMIUM_STYLE = """
QMainWindow, QWidget#root, QWidget#page, QStackedWidget { background: #121111; color: #F0EFED; }
QFrame#sidebar { background: #161514; border-right: 1px solid #302D2B; }
QFrame#topbar { background: #121111; border-bottom: 1px solid #302D2B; }
QFrame#railDivider { background: #302D2B; max-height: 1px; }
QStatusBar { background: #121111; color: #A39D99; font-size: 11px; }
QLabel#railVersion { color: #817A74; font-size: 10px; padding: 8px 14px; }
QLabel#topTitle { color: #D5D0C9; font-size: 13px; font-weight: 600; }
QLabel#title, QLabel#heroTitle, QLabel#section, QLabel#productTitle, QLabel#statValue, QLabel#newsTitle { font-family: 'Segoe UI Variable Display', 'Segoe UI'; }
QLabel#title { color: #F0EFED; font-size: 30px; font-weight: 600; }
QLabel#heroTitle { color: #F0EFED; font-size: 32px; font-weight: 600; }
QLabel#section { color: #F0EFED; font-size: 19px; font-weight: 600; }
QLabel#productTitle { color: #F0EFED; font-size: 20px; font-weight: 600; }
QLabel#subtitle { color: #B5AEA8; font-size: 14px; }
QLabel#body { color: #B5AEA8; font-size: 13px; }
QLabel#muted { color: #A39D99; font-size: 12px; }
QLabel#eyebrow { color: #F4CC0C; font-size: 10px; font-weight: 600; }
QLabel#settingTitle { color: #F0EFED; font-size: 14px; font-weight: 600; }
QLabel#statValue { color: #F0EFED; font-size: 24px; font-weight: 600; }
QPushButton { font-size: 13px; border-radius: 9px; color: #C4BEB8; qproperty-iconSize: 20px 20px; }
QPushButton:hover { background: #2C2927; color: #F0EFED; }
QPushButton:focus { border-color: #F4CC0C; }
QPushButton#nav, QPushButton#navactive { min-height: 24px; max-height: 24px; padding: 10px 13px; font-size: 13px; border: 1px solid transparent; border-radius: 9px; text-align: left; }
QPushButton#nav { color: #B5AEA8; }
QPushButton#nav:hover { background: #232120; color: #F0EFED; }
QPushButton#navactive { color: #F4CC0C; background: #352C07; border-color: #514521; font-weight: 600; }
QPushButton#navactive:hover { background: #3E340A; }
QPushButton#nav:focus, QPushButton#navactive:focus { border-color: #B29B35; }
QPushButton#primary { color: #16140A; background: #F4CC0C; border: 1px solid #F4CC0C; border-radius: 9px; padding: 10px 16px; font-weight: 600; text-align: center; }
QPushButton#primary:hover { background: #FFDC43; border-color: #FFDC43; }
QPushButton#primary:pressed { background: #DDB80B; }
QPushButton#secondary, QPushButton#danger, QPushButton#language, QPushButton#choice { background: #232120; color: #E0DBD5; border: 1px solid #3B3733; border-radius: 9px; padding: 10px 13px; font-weight: 500; }
QPushButton#secondary:hover, QPushButton#language:hover, QPushButton#choice:hover { background: #2C2927; border-color: #615A4D; }
QPushButton#quiet { color: #A39D99; background: transparent; border: 1px solid transparent; padding: 6px 12px; text-align: center; }
QPushButton#quiet:hover { color: #F0EFED; background: #2C2927; }
QPushButton#railSearch { background: #1D1B19; color: #A39D99; border: 1px solid #302D2B; padding: 10px; font-size: 12px; }
QPushButton#railSearch:hover { color: #F0EFED; border-color: #62573C; }
QPushButton:disabled, QPushButton#primary:disabled, QPushButton#secondary:disabled { background: #232120; color: #817A74; border-color: #302D2B; }
QPushButton#danger:hover { border-color: #C48170; color: #FFD7CB; }
QPushButton#choice { padding-right: 34px; min-width: 104px; text-align: left; }
QPushButton#choice::menu-indicator { image: none; width: 0; height: 0; }
QFrame#hero { background: qlineargradient(x1:0,y1:1,x2:1,y2:0,stop:0 #191817,stop:0.6 #1D1B19,stop:1 #292515); border: 1px solid #3D382A; border-radius: 18px; }
QFrame#card, QFrame#homeProduct, QFrame#libraryEntry, QFrame#sectionPanel { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #1D1B19,stop:1 #191817); border: 1px solid #302D2B; border-radius: 14px; }
QFrame#card:hover, QFrame#homeProduct:hover, QFrame#libraryEntry:hover { border-color: #62573C; }
QFrame#stat { background: #191817; border: 1px solid #302D2B; border-radius: 12px; }
QFrame#settingRow { border-bottom: 1px solid #302D2B; }
QPushButton#settingsTab { background: #191817; color: #A39D99; border: 1px solid #302D2B; border-radius: 9px; padding: 10px; text-align: center; font-size: 12px; }
QPushButton#settingsTab:hover { background: #232120; color: #F0EFED; }
QPushButton#settingsTab:checked { background: #352C07; color: #F4CC0C; border-color: #514521; }
QPushButton#favorite { padding: 8px; color: #A39D99; border: 1px solid #3B3733; background: #232120; }
QPushButton#favorite:checked { color: #F4CC0C; border-color: #514521; background: #352C07; }
QLineEdit { background: #161514; color: #F0EFED; border: 1px solid #3B3733; border-radius: 9px; padding: 11px 14px; selection-background-color: #F4CC0C; selection-color: #121111; }
QLineEdit:focus { border-color: #B29B35; background: #1D1B19; }
QComboBox { background: #232120; color: #E0DBD5; border: 1px solid #3B3733; border-radius: 9px; padding: 9px 12px; }
QComboBox QAbstractItemView { background: #232120; color: #F0EFED; selection-background-color: #352C07; border: 1px solid #514521; }
QMenu { background: #211F1D; color: #E0DBD5; border: 1px solid #4A4337; padding: 6px; }
QMenu::item { padding: 10px 30px; border-radius: 6px; }
QMenu::item:selected { background: #352C07; color: #F4CC0C; }
QWidget#activityCanvas, QDialog { background: #161514; }
QFrame#dialogHeader { background: #211F1D; border: 1px solid #3D382A; border-radius: 12px; }
QFrame#transferPanel { background: #211F1D; border-top: 1px solid #514521; }
QFrame#newsLead { background: #211F19; border: 1px solid #514521; border-radius: 16px; }
QFrame#newsStory { background: #191817; border: 1px solid #302D2B; border-radius: 14px; }
QFrame#newsLead:hover { border-color: #8A7130; }
QFrame#newsStory:hover { border-color: #62573C; }
QLabel#newsLeadTitle { font-family: 'Segoe UI Variable Display', 'Segoe UI'; font-size: 26px; font-weight: 600; color: #F0EFED; }
QLabel#newsCardTitle { font-family: 'Segoe UI Variable Display', 'Segoe UI'; font-size: 20px; font-weight: 600; color: #F0EFED; }
QLabel#newsSource { color: #F4CC0C; background: #302A18; border-radius: 5px; padding: 5px 8px; font-size: 10px; font-weight: 600; }
QPushButton#newsFilter { background: #191817; color: #B5AEA8; border: 1px solid #37332C; padding: 9px 13px; font-size: 12px; }
QPushButton#newsFilter:hover { background: #28241C; color: #F0EFED; border-color: #62573C; }
QPushButton#newsFilter:checked { color: #F4CC0C; background: #352C07; border-color: #776327; font-weight: 600; }
QTextBrowser { background: #191817; color: #D5D0C9; border: 1px solid #302D2B; border-radius: 12px; selection-background-color: #514521; }
QToolTip { background: #2C2927; color: #F0EFED; border: 1px solid #514521; padding: 8px; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 4px 1px; }
QScrollBar::handle:vertical { background: #4B4640; min-height: 36px; border-radius: 3px; }
QScrollBar::handle:vertical:hover { background: #827448; }
"""
