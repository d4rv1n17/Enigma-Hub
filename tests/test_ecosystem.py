import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import types
import unittest
from unittest.mock import patch, Mock
from urllib.error import HTTPError
from urllib.request import Request, ProxyHandler, build_opener

from hub_ecosystem import LaunchBroker, running_product


class BrokerTests(unittest.TestCase):
    def load_cube_client(self, path):
        # Import the real sibling client in package context so its Store helper
        # is exercised as well; no Qt application or Cube UI is imported.
        name = '_enigma_cube_protocol_test'
        package = types.ModuleType(name)
        package.__path__ = [str(path.parent)]
        with patch.dict(sys.modules, {name: package}):
            spec = importlib.util.spec_from_file_location(name + '.hub_link', path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        return module

    def setUp(self):
        self.broker = LaunchBroker()

    def tearDown(self):
        self.broker.close()

    def claim_http(self, ticket, product):
        request = Request(self.broker.endpoint, data=json.dumps(dict(ticket=ticket, product=product)).encode(), method='POST')
        with build_opener(ProxyHandler({})).open(request, timeout=3) as response:
            return response.status

    def test_ticket_is_product_bound_and_consumed_once(self):
        ticket = self.broker.issue('cube')
        with self.assertRaises(HTTPError):
            self.claim_http(ticket, 'disk')
        self.assertEqual(self.claim_http(ticket, 'cube'), 200)
        with self.assertRaises(HTTPError):
            self.claim_http(ticket, 'cube')

    def test_expired_and_forged_tickets_are_rejected(self):
        ticket = self.broker.issue('disk')
        self.broker._tickets[ticket] = ('disk', time.monotonic() - 1)
        self.assertFalse(self.broker.claim(ticket, 'disk'))
        self.assertFalse(self.broker.claim('forged', 'disk'))
        self.assertFalse(self.broker.claim({}, 'disk'))

    def test_no_launch_command_is_exposed_over_http(self):
        request = Request(self.broker.endpoint.replace('/claim', '/launch'), data=b'{}', method='POST')
        with self.assertRaises(HTTPError):
            build_opener(ProxyHandler({})).open(request, timeout=3)

    def test_cube_client_claims_real_ticket_and_scrubs_environment(self):
        path = Path(__file__).resolve().parents[2] / 'EnigmaCube/Enigma-Cube/enigma_timer/hub_link.py'
        if not path.is_file():
            self.skipTest('Sibling Cube repository is not present')
        module = self.load_cube_client(path)
        environment = self.broker.environment('cube')
        with patch.dict(os.environ, environment, clear=True):
            self.assertTrue(module.claim_launch())
            self.assertNotIn('ENIGMA_HUB_TICKET', os.environ)
            self.assertNotIn('ENIGMA_HUB_ENDPOINT', os.environ)
            self.assertFalse(module.claim_launch())

    def test_cube_rejects_remote_ticket_endpoints_without_network(self):
        path = Path(__file__).resolve().parents[2] / 'EnigmaCube/Enigma-Cube/enigma_timer/hub_link.py'
        if not path.is_file():
            self.skipTest('Sibling Cube repository is not present')
        module = self.load_cube_client(path)
        for endpoint in ('https://example.com/claim', 'http://127.0.0.1:80/claim?secret=1', 'http://user@127.0.0.1/claim'):
            with patch.dict(os.environ, ENIGMA_HUB_ENDPOINT=endpoint, ENIGMA_HUB_TICKET='secret'), patch.object(module, 'build_opener') as opener:
                self.assertFalse(module.claim_launch())
                opener.assert_not_called()

    @unittest.skipUnless(sys.platform == 'win32', 'Windows process enumeration')
    def test_process_check_matches_exact_path(self):
        self.assertTrue(running_product(sys.executable))
        self.assertFalse(running_product(Path(tempfile.gettempdir()) / 'not-an-enigma-exe.exe'))

    @unittest.skipUnless(sys.platform == 'win32', 'Windows registration')
    def test_registered_hub_requires_supported_marker_and_executable_version(self):
        from hub_ecosystem import installed_hub_ready
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            exe = root / 'EnigmaHub.exe'
            exe.write_bytes(b'fixture')
            marker = root / '.enigma-hub-install.json'
            marker.write_text(json.dumps(dict(product='Enigma Hub', version='1.3.0')))
            with patch('winreg.OpenKey'), patch('winreg.QueryValueEx', return_value=(folder, 1)), \
                    patch('hub_products.executable_version', return_value='1.3.0'):
                self.assertTrue(installed_hub_ready())
                with patch('hub_products.executable_version', return_value='1.2.3'):
                    self.assertFalse(installed_hub_ready())
                marker.write_text('{broken')
                self.assertFalse(installed_hub_ready())


class HubRoutingTests(unittest.TestCase):
    def setUp(self):
        import enigma_hub as hub
        from test_experience import APP
        self.hub, self.app = hub, APP
        self.temp = tempfile.TemporaryDirectory()
        self.patches = [patch.object(hub, 'APPDATA', Path(self.temp.name)),
                        patch.object(hub, 'STATE_FILE', Path(self.temp.name) / 'settings.json'),
                        patch.object(hub.Hub, 'load_news'), patch.object(hub.Hub, 'check_updates'),
                        patch.object(hub.Hub, 'check_hub_update')]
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

    def test_custom_product_path_is_adopted_and_routed(self):
        executable = Path(self.temp.name) / 'EnigmaDisk.exe'
        executable.write_bytes(b'test')
        with patch.object(self.window, 'launch_product') as launch:
            self.window.ecosystem_request(dict(product='disk', action='launch', exe=str(executable)))
            launch.assert_called_once_with(self.hub.PRODUCTS[1])
        self.assertEqual(self.window.state['paths']['disk'], self.temp.name)

    def test_wrong_executable_never_launches(self):
        executable = Path(self.temp.name) / 'other.exe'
        executable.write_bytes(b'test')
        with patch.object(self.window, 'launch_product') as launch:
            self.window.ecosystem_request(dict(product='disk', action='launch', exe=str(executable)))
            launch.assert_not_called()

    def test_control_background_request_never_restores_or_navigates_hub(self):
        with patch.object(self.window, 'launch_product') as launch, patch.object(self.window, 'restore_window') as restore, \
                patch.object(self.window, 'navigate') as navigate, patch.object(self.window, 'ensure_ecosystem_tray'):
            self.window.ecosystem_request(dict(product='control', action='launch', background=True))
            launch.assert_called_once_with(self.hub.PRODUCTS[2], background=True)
            restore.assert_not_called()
            navigate.assert_not_called()

    def test_all_direct_app_launches_leave_hub_hidden(self):
        with patch.object(self.window, 'launch_product') as launch, patch.object(self.window, 'restore_window') as restore, patch.object(self.window, 'navigate') as navigate:
            for product in self.hub.PRODUCTS:
                self.window.ecosystem_request(dict(product=product['id'], action='launch'))
            self.assertEqual(launch.call_count, 3)
            restore.assert_not_called()
            navigate.assert_not_called()

    def test_close_and_finished_companion_keep_tray_and_broker_alive(self):
        from PyQt5.QtGui import QCloseEvent
        event = QCloseEvent()
        with patch.object(self.hub.QSystemTrayIcon, 'isSystemTrayAvailable', return_value=True), patch.object(self.window, 'ensure_ecosystem_tray'), patch.object(self.window, 'ecosystem_active', return_value=False):
            self.window.closeEvent(event)
        self.assertFalse(event.isAccepted())
        self.assertFalse(self.window.closing)
        self.assertFalse(self.window.isVisible())
        with patch.object(self.window, 'close') as close:
            self.window.poll_ecosystem()
            close.assert_not_called()

    def test_repeated_launch_clicks_only_spawn_once(self):
        product = self.hub.PRODUCTS[0]
        exe = Path(self.temp.name) / product['exe']
        exe.write_bytes(b'fixture')
        self.window.state['paths']['cube'] = self.temp.name
        with patch.object(self.hub, 'STORE_MODE', False), patch.object(self.hub, 'LaunchBroker'), patch.object(self.hub.subprocess, 'Popen') as spawn:
            self.window.launch_product(product)
            self.window.launch_product(product)
            spawn.assert_called_once()
            self.assertTrue(self.window.launch_pending('cube'))

    def test_control_update_requires_new_hub_before_download(self):
        with patch.object(sys, 'frozen', True, create=True), \
                patch.object(self.hub, 'installed_hub_ready', return_value=False) as ready, \
                patch.object(self.window, 'notify') as notify, patch.object(self.hub, 'ProductWorker') as worker:
            self.window.start_task(self.hub.PRODUCTS[2], 'install')
            ready.assert_called_once_with((1, 4, 0, 0))
            self.assertIn('1.4.0', notify.call_args.args[1])
            worker.assert_not_called()

    def test_unregistered_packaged_hub_blocks_install_before_creating_worker(self):
        with patch.object(sys, 'frozen', True, create=True), \
                patch.object(self.hub, 'installed_hub_ready', return_value=False), \
                patch.object(self.window, 'notify') as notify, patch.object(self.hub, 'ProductWorker') as worker:
            for action in ('install', 'update'):
                self.window.start_task(self.hub.PRODUCTS[0], action)
            self.assertEqual(notify.call_count, 2)
            self.assertIn('EnigmaHubSetup.exe', notify.call_args.args[1])
            worker.assert_not_called()

    def test_running_product_cannot_be_updated_or_removed(self):
        with patch.object(self.hub, 'running_product', return_value=True), patch.object(self.window, 'notify') as notify, patch.object(self.hub, 'ProductWorker') as worker:
            for action in ('install', 'update', 'remove'):
                self.window.start_task(self.hub.PRODUCTS[1], action)
            self.assertEqual(notify.call_count, 3)
            worker.assert_not_called()

    def test_quit_does_not_terminate_running_products(self):
        process = Mock()
        process.poll.return_value = None
        self.window.ecosystem_processes = [process]
        self.window.quit_ecosystem()
        process.kill.assert_not_called()
        process.terminate.assert_not_called()

    def test_tray_actions_launch_correct_products_and_can_be_shown_again(self):
        with patch.object(self.window, 'launch_product') as launch, patch.object(self.window, 'is_installed', side_effect=lambda p: p['id'] == 'cube'):
            self.window.ensure_ecosystem_tray()
            popup = self.window.build_tray_popup()
            self.assertEqual(set(popup.product_buttons), {'cube'})
            popup.product_buttons['cube'].click()
            launch.assert_called_once_with(self.hub.PRODUCTS[0])
            self.window.ecosystem_tray.hide()
            self.window.ensure_ecosystem_tray()
            self.assertTrue(self.window.ecosystem_tray.isVisible())
            self.window.ecosystem_tray.hide()

    def test_tray_popup_keeps_quit_disabled_during_installation(self):
        with patch.object(self.window, 'product_busy', return_value=True), patch.object(self.window, 'is_installed', return_value=True):
            popup = self.window.build_tray_popup()
            self.assertFalse(popup.buttons[-1].isEnabled())
            self.assertTrue(popup.buttons[0].isEnabled())
            self.assertTrue(all(not button.isEnabled() for button in popup.product_buttons.values()))

    def test_tray_popup_stays_in_work_area_and_supports_escape_and_arrows(self):
        from PyQt5.QtCore import Qt
        from PyQt5.QtTest import QTest
        with patch.object(self.window, 'is_installed', side_effect=lambda p: p['id'] == 'cube'):
            popup = self.window.build_tray_popup()
            area = self.app.primaryScreen().availableGeometry()
            for point in (area.topLeft(), area.bottomRight()):
                popup.show_at(point)
                self.app.processEvents()
                self.assertFalse(self.window.isVisible())
                self.assertTrue(area.contains(popup.geometry()))
                self.assertIs(popup.focusWidget(), popup.buttons[0])
                QTest.keyClick(popup, Qt.Key_Down)
                self.assertIs(popup.focusWidget(), popup.buttons[1])
                QTest.keyClick(popup, Qt.Key_Escape)
                self.assertFalse(popup.isVisible())
