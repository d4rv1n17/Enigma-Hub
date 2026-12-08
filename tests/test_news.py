"""Website data parsing, refresh isolation, localization and offline persistence."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import hub_news as news


def post(identity='new-hub', published='2026-12-07'):
    return dict(id=identity, date=published, tag='hub', link='news.html#' + identity,
                title={'en': 'A new Hub', 'ru': 'Новый Хаб', 'ro': 'Un Hub nou'},
                text={'en': 'News from the studio.', 'ru': 'Новости студии.', 'ro': 'Noutățile studioului.'})


def feed(posts):
    return 'window.ENIGMA_NEWS = ' + json.dumps(posts, ensure_ascii=False) + ';'


class WebsiteNewsTests(unittest.TestCase):
    def test_current_site_syntax_comments_quoted_strings_and_trailing_commas(self):
        source = r'''// public data
window.ENIGMA_NEWS = [{id:'one', date:'2026-12', tag:'studio', link:'news.html#one',
title:{en:'Studio\'s news', ru:'Новости',}, text:{en:'Keep commas, } and // inside text.',},},];'''
        rows = news.website_rows(source)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['title'], "Studio's news")
        self.assertIn('commas, }', rows[0]['body'])
        self.assertEqual(rows[0]['date'], '2026-12')

    def test_javascript_is_rejected_instead_of_executed(self):
        for source in ('window.ENIGMA_NEWS = alert(1);',
                       'window.ENIGMA_NEWS = []; alert(1);',
                       'window.ENIGMA_NEWS = [{title: stealSecrets}];',
                       'window.ENIGMA_NEWS = [process.env];',
                       'window.ENIGMA_NEWS = [new Object()];'):
            with self.subTest(source=source), self.assertRaises(ValueError):
                news.parse_literal(source)

    def test_duplicate_properties_and_excessive_nesting_are_rejected(self):
        for source in ('window.ENIGMA_NEWS = [{id:"a", id:"b"}];',
                       'window.ENIGMA_NEWS = ' + '[' * 40 + ']' * 40 + ';',
                       'window.ENIGMA_NEWS = [' + ' ' * news.MAX_BYTES + '];'):
            with self.assertRaises(ValueError):
                news.parse_literal(source)

    def test_language_fallback_and_stored_translations(self):
        row = news.website_rows(feed([post()]))[0]
        self.assertEqual(news.localize(row, 'ru')['title'], 'Новый Хаб')
        self.assertEqual(news.localize(row, 'ro')['body'], 'Noutățile studioului.')
        self.assertEqual(news.localize(row, 'de')['title'], 'A new Hub')
        self.assertEqual(row['title'], 'A new Hub')

    def test_invalid_dates_and_dangerous_links_do_not_replace_cache_with_empty_data(self):
        for value in ('javascript:alert(1)', '//evil.example/news', 'https://enigmastudioo.com.evil.example/',
                      'https://user@enigmastudioo.com/news.html', 'https://github.com/other/project'):
            item = post()
            item['link'] = value
            with self.subTest(link=value), self.assertRaises(ValueError):
                news.website_rows(feed([item]))
        with self.assertRaises(ValueError):
            news.website_rows(feed([post(published='2026-02-30')]))
        self.assertEqual(news.website_rows(feed([])), [])

    def test_duplicate_posts_are_collapsed_and_dates_sorted(self):
        rows = news.website_rows(feed([post('old', '2022-01'), post(), post()]))
        self.assertEqual([row['tag'] for row in rows], ['new-hub', 'old'])

    def test_site_story_precedes_same_date_release_regardless_of_network_completion_order(self):
        story = news.website_rows(feed([post()]))[0]
        release = dict(story, source='github', name='Enigma Cube')
        self.assertEqual(news.sorted_news([release, story]), news.sorted_news([story, release]))
        self.assertEqual(news.sorted_news([release, story])[0]['source'], 'website')

    def test_response_size_and_redirect_are_bounded(self):
        class Response(io.BytesIO):
            def geturl(self):
                return 'https://www.enigmastudioo.com/src/news.js'
        with patch.object(news, 'urlopen', return_value=Response(feed([post()]).encode())) as fetch:
            self.assertEqual(len(news.fetch_website('1.7.1')), 1)
            self.assertEqual(fetch.call_args.kwargs['timeout'], 8)
        with patch.object(news, 'urlopen', return_value=Response(b' ' * (news.MAX_BYTES + 1))):
            with self.assertRaises(ValueError):
                news.fetch_website('1.7.1')
        response = Response(b'')
        response.geturl = lambda: 'https://evil.example/news.js'
        with patch.object(news, 'urlopen', return_value=response), self.assertRaises(ValueError):
            news.fetch_website('1.7.1')


class NewsUiTests(unittest.TestCase):
    def setUp(self):
        import enigma_hub as hub
        from test_experience import APP
        self.hub, self.app = hub, APP
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.patches = [patch.object(hub, 'APPDATA', self.root), patch.object(hub, 'STATE_FILE', self.root / 'settings.json'),
                        patch.object(hub.Hub, 'load_news'), patch.object(hub.Hub, 'check_updates'), patch.object(hub.Hub, 'check_hub_update')]
        for item in self.patches:
            item.start()
        self.window = hub.Hub()

    def tearDown(self):
        self.window.ecosystem_quit = True
        self.window.close()
        self.window.deleteLater()
        self.app.processEvents()
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def test_website_success_preserves_releases_and_survives_offline_language_switch(self):
        release = dict(name='Enigma Cube', tag='3.3', title='Release', body='Notes', date='2026-11-01', url='https://github.com/d4rv1n17/Enigma-Cube/releases')
        self.window.news_items = [release]
        self.window.finish_news_refresh({news.PUBLISHER: news.website_rows(feed([post()]))}, ['GitHub offline'])
        self.assertEqual(len(self.window.news_items), 2)
        saved = self.hub.read_news_file(self.root / 'news-cache.json')
        self.assertEqual(len(saved), 2)
        self.window.change_language('ru')
        story = next(row for row in self.window.news_items if row['name'] == news.PUBLISHER)
        self.assertEqual(story['title'], 'Новый Хаб')
        previous = list(self.window.news_items)
        self.window.finish_news_refresh({}, ['offline'])
        self.assertEqual(self.window.news_items, previous)

    def test_refresh_replaces_site_snapshot_instead_of_accumulating_removed_posts(self):
        self.window.news_items = news.website_rows(feed([post('old')]))
        self.window.finish_news_refresh({news.PUBLISHER: news.website_rows(feed([post('new')]))}, [])
        self.assertEqual([row['tag'] for row in self.window.news_items], ['new'])
        self.window.finish_news_refresh({news.PUBLISHER: []}, [])
        self.assertEqual(self.window.news_items, [])

    def test_refresh_timer_respects_disabled_automatic_checks(self):
        self.assertEqual(self.window.news_timer.interval(), 15 * 60 * 1000)
        with patch.object(self.window, 'load_news') as load:
            self.window.state['auto_check'] = False
            self.window.news_timer.timeout.emit()
            load.assert_not_called()
            self.window.state['auto_check'] = True
            self.window.news_timer.timeout.emit()
            load.assert_called_once()

    def test_worker_keeps_successful_source_when_other_sources_fail(self):
        result = []
        worker = self.hub.NewsWorker()
        worker.loaded.connect(lambda rows, errors: result.append((rows, errors)))
        with patch.object(news, 'fetch_website', return_value=news.website_rows(feed([post()]))), patch.object(self.hub, 'urlopen', side_effect=OSError('GitHub offline')):
            worker.run()
        self.assertEqual(len(result[0][0][news.PUBLISHER]), 1)
        self.assertEqual(len(result[0][1]), 3)

    def test_store_website_story_opens_editorial_website_not_store_updates(self):
        story = news.website_rows(feed([post()]))[0]
        with patch.object(self.hub, 'STORE_MODE', True), patch.object(self.window, 'present_dialog') as present, patch.object(self.hub.webbrowser, 'open') as open_site, patch.object(self.hub.store_channel, 'open_updates') as updates:
            self.window.read_article(story)
            dialog = present.call_args.args[0]
            button = next(b for b in dialog.findChildren(self.hub.QPushButton) if b.text() == self.hub.tr('open_site'))
            button.click()
            open_site.assert_called_once_with(story['url'])
            updates.assert_not_called()
            dialog.deleteLater()

    def test_release_success_does_not_remove_cached_website_stories(self):
        self.window.news_items = news.website_rows(feed([post()]))
        release = dict(name='Enigma Cube', tag='3.3', title='Release', body='Notes', date='2026-11-01', url='https://github.com/d4rv1n17/Enigma-Cube/releases')
        self.window.finish_news_refresh({'Enigma Cube': [release]}, ['Website offline'])
        self.assertEqual({row['name'] for row in self.window.news_items}, {news.PUBLISHER, 'Enigma Cube'})

    def test_source_filters_preserve_cached_items_and_handle_empty_results(self):
        self.window.news_items = []
        rows = news.website_rows(feed([post('one'), post('two')]))
        self.window.finish_news_refresh({news.PUBLISHER: rows}, [])
        self.window.filter_news('releases')
        self.assertEqual(self.window.news_count.text(), '0 / 2')
        self.assertEqual(len(self.window.news_items), 2)
        self.assertTrue(self.window.news_filter_buttons['releases'].isChecked())
        self.window.filter_news('studio')
        self.assertEqual(self.window.news_count.text(), '2 / 2')
        self.assertEqual(self.window.news_grid.count(), 1)

    def test_responsive_story_cards_keep_artwork_labels_and_buttons_separate(self):
        self.window.news_items = []
        rows = news.website_rows(feed([post('one'), post('two'), post('three')]))
        rows[1]['title'] = 'A longer studio headline that wraps across several lines ' * 5
        rows[1].pop('titles')
        self.window.finish_news_refresh({news.PUBLISHER: rows}, [])
        self.window.navigate(3, False)
        self.window.show()
        for width in (820, 1040, 1440):
            self.window.resize(width, 850)
            self.app.processEvents()
            self.app.processEvents()
            self.assertLessEqual(self.window.stack.currentWidget().horizontalScrollBar().maximum(), 1)
            for card in self.window.findChildren(self.hub.QFrame):
                if card.objectName() != 'newsStory' or not card.isVisible() or card.property('newsTag') is None:
                    continue
                picture = card.findChild(self.hub.NewsArt)
                badge = next(label for label in card.findChildren(self.hub.QLabel) if label.objectName() == 'newsSource')
                title = next(label for label in card.findChildren(self.hub.QLabel) if label.objectName() == 'newsCardTitle')
                button = card.findChild(self.hub.QPushButton)
                self.assertLess(picture.geometry().bottom(), badge.geometry().top())
                self.assertGreaterEqual(title.height(), title.heightForWidth(title.width()))
                self.assertLess(button.geometry().bottom(), card.height())

    def test_filter_number_slots_and_button_positions_do_not_move_when_selected(self):
        from PyQt5.QtGui import QFontMetricsF
        rows = news.website_rows(feed([post('item-' + str(i)) for i in range(20)]))
        self.window.news_items = []
        self.window.finish_news_refresh({news.PUBLISHER: rows}, [])
        self.window.show()
        self.window.navigate(3, False)
        self.app.processEvents()
        before = {key: (button.geometry(), button.countRect()) for key, button in self.window.news_filter_buttons.items()}
        for selected in ('studio', 'releases', 'all'):
            self.window.news_filter_buttons[selected].click()
            self.app.processEvents()
            for key, button in self.window.news_filter_buttons.items():
                self.assertEqual((button.geometry(), button.countRect()), before[key])
                self.assertGreaterEqual(button.countRect().left(), 13 + QFontMetricsF(button.label_font()).horizontalAdvance(button.text()) + 10)
