"""Startup overlay lifecycle and keyboard escape must never block the workspace."""
import unittest
from PyQt5.QtCore import Qt
from PyQt5.QtTest import QTest
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton
from hub_visuals import StartupIntro

APP = QApplication.instance() or QApplication([])


class IntroTests(unittest.TestCase):
    def test_resize_and_escape_complete_once_without_closing_parent(self):
        parent = QWidget()
        parent.resize(1040, 625)
        parent.show()
        overlay = StartupIntro('ru', True, parent)
        completed = []
        overlay.finished.connect(lambda: completed.append(True))
        overlay.show()
        parent.resize(820, 600)
        APP.processEvents()
        self.assertEqual(overlay.geometry(), parent.rect())
        self.assertEqual(overlay.findChildren(QPushButton), [])
        QTest.keyClick(overlay, Qt.Key_Escape)
        overlay.finish()
        self.assertEqual(completed, [True])
        self.assertTrue(parent.isVisible())
        self.assertTrue(parent.isEnabled())
        self.assertFalse(overlay.timer.isActive())
        parent.close()
        parent.deleteLater()
        APP.processEvents()

    def test_reduced_motion_finishes_without_waiting_for_full_animation(self):
        parent = QWidget()
        parent.resize(820, 600)
        parent.show()
        overlay = StartupIntro('en', False, parent)
        completed = []
        overlay.finished.connect(lambda: completed.append(True))
        overlay.show()
        # Give the event loop some scheduling headroom on busy build machines,
        # while still requiring completion well before the 3.4-second intro.
        for _ in range(75):
            if completed:
                break
            QTest.qWait(20)
        self.assertEqual(completed, [True])
        self.assertTrue(parent.isVisible())
        parent.close()
        parent.deleteLater()
        APP.processEvents()
