"""Copy and bounded persisted state for the workspace features."""
LANGUAGES = ('en', 'ru', 'ro', 'de', 'es', 'fr')
COPY = {
 'quick_apps': ('Applications', 'Приложения', 'Aplicații', 'Anwendungen', 'Aplicaciones', 'Applications'),
 'quick_commands': ('Hub commands', 'Команды Хаба', 'Comenzi Hub', 'Hub-Befehle', 'Comandos de Hub', 'Commandes du Hub'),
 'quick_games': ('Games', 'Игры', 'Jocuri', 'Spiele', 'Juegos', 'Jeux'),
 'quick_caption': ('Your workspace, one shortcut away.', 'Ваше рабочее пространство — одним нажатием.', 'Spațiul tău de lucru, la o tastă distanță.', 'Dein Arbeitsbereich, nur einen Tastendruck entfernt.', 'Tu espacio de trabajo, a una tecla.', 'Votre espace de travail, à portée de touche.'),
 'quick_empty': ('No matches found', 'Ничего не найдено', 'Niciun rezultat', 'Keine Treffer', 'Sin resultados', 'Aucun résultat'),
 'quick_empty_note': ('Try another app name or command.', 'Попробуйте другое название приложения или команды.', 'Încearcă alt nume de aplicație sau comandă.', 'Anderen App-Namen oder Befehl versuchen.', 'Prueba otro nombre de app o comando.', 'Essayez un autre nom d’app ou une commande.'),
 'quick_matches': ('Results', 'Найдено', 'Rezultate', 'Treffer', 'Resultados', 'Résultats'),
 'quick_navigate': ('Navigate', 'Выбрать', 'Navigare', 'Navigieren', 'Navegar', 'Parcourir'),
 'quick_open': ('Open', 'Открыть', 'Deschide', 'Öffnen', 'Abrir', 'Ouvrir'),
 'quick_close': ('Close', 'Закрыть', 'Închide', 'Schließen', 'Cerrar', 'Fermer'),
 'quick_cube': ('Timer · Training · Statistics', 'Таймер · Обучение · Статистика', 'Cronometru · Antrenament · Statistici', 'Timer · Training · Statistik', 'Cronómetro · Entrenamiento · Estadísticas', 'Chronomètre · Entraînement · Statistiques'),
 'quick_disk': ('Storage · Snapshots · Disk map', 'Место на диске · Снимки · Карта', 'Stocare · Instantanee · Hartă', 'Speicher · Snapshots · Speicherkarte', 'Almacenamiento · Instantáneas · Mapa', 'Stockage · Instantanés · Carte'),
 'quick_control': ('Displays · Audio · Capture', 'Мониторы · Звук · Захват', 'Ecrane · Audio · Captură', 'Bildschirme · Audio · Aufnahme', 'Pantallas · Audio · Captura', 'Écrans · Audio · Capture'),
 'quick_home_note': ('Open your Enigma workspace', 'Открыть рабочее пространство Enigma', 'Deschide spațiul Enigma', 'Enigma-Arbeitsbereich öffnen', 'Abre tu espacio Enigma', 'Ouvrir votre espace Enigma'),
 'quick_settings_note': ('Language, appearance and preferences', 'Язык, оформление и параметры', 'Limbă, aspect și preferințe', 'Sprache, Darstellung und Einstellungen', 'Idioma, apariencia y preferencias', 'Langue, apparence et préférences'),
 'quick_news_note': ('Studio stories and product updates', 'Новости студии и обновления', 'Noutăți și actualizări', 'Studio-News und Produktupdates', 'Noticias y novedades de productos', 'Actualités et mises à jour'),
 'quick_downloads_note': ('Downloads and update controls', 'Загрузки и управление обновлениями', 'Descărcări și actualizări', 'Downloads und Updates verwalten', 'Descargas y actualizaciones', 'Téléchargements et mises à jour'),
 'backups': ('Settings backups', 'Резервные копии настроек', 'Copii ale setărilor', 'Sicherung der Einstellungen', 'Copias de ajustes', 'Sauvegardes des paramètres'),
 'backup_auto': ('Automatic settings backups', 'Автоматические копии настроек', 'Copii automate ale setărilor', 'Automatische Sicherungen', 'Copias automáticas', 'Sauvegardes automatiques'),
 'backup_note': ('Website apps: before updates. Store apps: daily while Hub runs. The last 10 copies per app are kept. Cube solve history is preserved when restoring.', 'Версия с сайта: перед обновлением. Store: раз в день, пока работает Hub. Хранятся последние 10 копий для каждого приложения. История сборок Cube при восстановлении сохраняется.', 'Aplicații de pe site: înainte de actualizări. Store: zilnic cât rulează Hub. Se păstrează 10 copii per aplicație. Istoricul Cube este păstrat.', 'Website-Apps: vor Updates. Store-Apps: täglich, solange Hub läuft. Zehn Kopien je App. Cube-Zeiten bleiben beim Wiederherstellen erhalten.', 'Apps de la web: antes de actualizar. Store: cada día mientras Hub funciona. Diez copias por app. Se conserva el historial de Cube.', 'Apps du site : avant mise à jour. Store : chaque jour lorsque Hub fonctionne. Dix copies par app. L’historique Cube est conservé.'),
 'backup_create': ('Back up settings', 'Создать копию настроек', 'Copiază setările', 'Einstellungen sichern', 'Guardar ajustes', 'Sauvegarder'),
 'backup_restore': ('Restore settings', 'Восстановить настройки', 'Restabilește setările', 'Wiederherstellen', 'Restaurar ajustes', 'Restaurer'),
 'backup_empty': ('No saved settings or backups yet.', 'Пока нет сохранённых настроек или копий.', 'Nu există setări sau copii salvate.', 'Noch keine Einstellungen oder Sicherungen.', 'No hay ajustes o copias guardados.', 'Aucun paramètre ou sauvegarde enregistré.'),
 'backup_saved': ('Settings backup saved.', 'Резервная копия настроек сохранена.', 'Copia setărilor a fost salvată.', 'Sicherung gespeichert.', 'Copia guardada.', 'Sauvegarde enregistrée.'),
 'backup_confirm': ('Restore this settings snapshot? The app must be closed. Current settings will be backed up first.', 'Восстановить эту копию настроек? Приложение должно быть закрыто. Перед восстановлением сохраним текущие настройки.', 'Restabilești această copie? Închide aplicația. Setările actuale vor fi copiate mai întâi.', 'Diese Einstellungen wiederherstellen? App schließen. Die aktuellen Einstellungen werden zuerst gesichert.', '¿Restaurar esta copia? Cierra la app. Primero se guardarán los ajustes actuales.', 'Restaurer cette copie ? Fermez l’app. Les paramètres actuels seront sauvegardés au préalable.'),
 'backup_restored': ('Settings restored. Open the app to use them.', 'Настройки восстановлены. Откройте приложение, чтобы применить их.', 'Setări restabilite. Deschide aplicația.', 'Einstellungen wiederhergestellt. App öffnen.', 'Ajustes restaurados. Abre la app.', 'Paramètres restaurés. Ouvrez l’app.'),
 'quick_launch': ('Quick launch', 'Быстрый запуск', 'Lansare rapidă', 'Schnellstart', 'Inicio rápido', 'Lancement rapide'),
 'quick_enabled': ('Global quick-launch shortcut', 'Глобальная клавиша быстрого запуска', 'Comandă rapidă globală', 'Globaler Schnellstart', 'Atajo global de inicio', 'Raccourci global'),
 'quick_note': ('Find installed apps and games or run Hub commands without opening the main window.', 'Поиск установленных приложений, игр и команд без открытия главного окна Хаба.', 'Caută aplicații, jocuri și comenzi fără fereastra principală.', 'Installierte Apps, Spiele und Befehle ohne Hauptfenster finden.', 'Busca apps, juegos y comandos sin abrir la ventana principal.', 'Recherchez apps, jeux et commandes sans la fenêtre principale.'),
 'quick_key': ('Shortcut', 'Сочетание клавиш', 'Comandă rapidă', 'Tastenkombination', 'Combinación', 'Combinaison'),
 'quick_search': ('Search apps, games and commands…', 'Найти приложение, игру или команду…', 'Caută aplicații, jocuri și comenzi…', 'Apps, Spiele und Befehle suchen…', 'Buscar apps, juegos y comandos…', 'Rechercher apps, jeux et commandes…'),
 'quick_conflict': ('This shortcut is unavailable. Choose another combination.', 'Это сочетание занято или недоступно. Выберите другое.', 'Comanda este ocupată. Alege alta.', 'Diese Kombination ist nicht verfügbar. Andere wählen.', 'El atajo no está disponible. Elige otro.', 'Ce raccourci est indisponible. Choisissez-en un autre.'),
 'downloads': ('Downloads', 'Загрузки', 'Descărcări', 'Downloads', 'Descargas', 'Téléchargements'),
 'queue_add': ('Add download', 'Добавить загрузку', 'Adaugă descărcare', 'Download hinzufügen', 'Añadir descarga', 'Ajouter un téléchargement'),
 'queue_resume': ('Start / resume queue', 'Запустить / продолжить очередь', 'Pornește / reia coada', 'Warteschlange starten', 'Iniciar / continuar cola', 'Démarrer / reprendre la file'),
 'queue_pause': ('Stop after current task', 'Остановить после текущей задачи', 'Oprește după sarcina curentă', 'Nach aktuellem Vorgang anhalten', 'Detener tras la tarea actual', 'Arrêter après la tâche en cours'),
 'queue_empty': ('The download queue is empty.', 'Очередь загрузок пуста.', 'Coada de descărcări este goală.', 'Keine Downloads in der Warteschlange.', 'La cola está vacía.', 'La file est vide.'),
 'queued': ('Added to download queue', 'Добавлено в очередь загрузок', 'Adăugat în coadă', 'Zur Warteschlange hinzugefügt', 'Añadido a la cola', 'Ajouté à la file'),
 'paused': ('Paused — progress is saved', 'Пауза — прогресс сохранён', 'În pauză — progres salvat', 'Pausiert — Fortschritt gespeichert', 'En pausa — progreso guardado', 'En pause — progression conservée'),
 'pause': ('Pause', 'Пауза', 'Pauză', 'Pause', 'Pausar', 'Pause'),
 'resume': ('Resume', 'Продолжить', 'Reia', 'Fortsetzen', 'Continuar', 'Reprendre'),
 'waiting': ('Waiting', 'Ожидает', 'În așteptare', 'Wartet', 'En espera', 'En attente'),
 'downloads_store': ('Microsoft Store manages downloads, pausing and app updates for this edition.', 'В этой версии загрузками, паузой и обновлениями управляет Microsoft Store.', 'Microsoft Store gestionează descărcările și actualizările.', 'Microsoft Store verwaltet Downloads und Updates dieser Ausgabe.', 'Microsoft Store gestiona las descargas y actualizaciones.', 'Microsoft Store gère les téléchargements et mises à jour.'),
 'remove_queue': ('Remove from queue', 'Убрать из очереди', 'Elimină din coadă', 'Aus Warteschlange entfernen', 'Quitar de la cola', 'Retirer de la file'),
 'move_up': ('Move up', 'Выше', 'Mută în sus', 'Nach oben', 'Subir', 'Monter'),
 'queue_error': ('Queue paused. Fix the problem and resume to retry.', 'Очередь приостановлена. Устраните проблему и продолжите, чтобы повторить задачу.', 'Coada este oprită. Rezolvă problema și reia.', 'Warteschlange pausiert. Problem beheben und erneut starten.', 'Cola pausada. Resuelve el problema y continúa.', 'File en pause. Corrigez le problème puis reprenez.'),
 'subscriptions': ('Subscriptions', 'Подписки', 'Abonamente', 'Abonnements', 'Suscripciones', 'Abonnements'),
 'unread_only': ('Unread only', 'Только непрочитанные', 'Doar necitite', 'Nur ungelesene', 'Solo sin leer', 'Non lues uniquement'),
 'mark_read': ('Mark all as read', 'Отметить всё прочитанным', 'Marchează toate ca citite', 'Alle als gelesen markieren', 'Marcar todo como leído', 'Tout marquer comme lu'),
 'new': ('NEW', 'НОВОЕ', 'NOU', 'NEU', 'NUEVO', 'NOUVEAU'),
 'studio_games': ('Studio and games', 'Студия и игры', 'Studio și jocuri', 'Studio und Spiele', 'Estudio y juegos', 'Studio et jeux'),
}


def copy(key, language):
    return COPY[key][LANGUAGES.index(language) if language in LANGUAGES else 0]


def sanitize(state):
    for key in ('backup_auto', 'quick_launch', 'news_unread_only'):
        state[key] = state.get(key, key == 'backup_auto') if isinstance(state.get(key, key == 'backup_auto'), bool) else key == 'backup_auto'
    if state.get('quick_key') not in ('ctrl_alt_space', 'ctrl_shift_space', 'ctrl_alt_k'):
        state['quick_key'] = 'ctrl_alt_space'
    subscriptions = state.get('news_subscriptions', ['hub', 'cube', 'disk', 'control', 'studio'])
    state['news_subscriptions'] = list(dict.fromkeys(v for v in subscriptions if v in ('hub', 'cube', 'disk', 'control', 'studio'))) if isinstance(subscriptions, list) else ['hub', 'cube', 'disk', 'control', 'studio']
    read = state.get('news_read', {})
    state['news_read'] = {k: v for k, v in list(read.items())[-1000:] if isinstance(k, str) and len(k) < 300 and isinstance(v, str)} if isinstance(read, dict) else {}
    queue = state.get('download_queue', [])
    state['download_queue'] = []
    if isinstance(queue, list):
        for job in queue[:20]:
            if isinstance(job, dict) and job.get('product') in ('cube', 'disk', 'control') and job.get('action') in ('install', 'update') and job['product'] not in [j['product'] for j in state['download_queue']]:
                state['download_queue'].append({'product': job['product'], 'action': job['action']})
    return state
