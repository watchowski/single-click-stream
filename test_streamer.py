import sys
import unittest
from unittest.mock import patch

import streamer


class LaunchTests(unittest.TestCase):
    def test_unknown_option_does_not_go_live(self):
        with patch.object(sys, "argv", ["streamer.py", "--panle"]), patch.object(streamer, "post_existing") as post:
            with self.assertRaises(SystemExit):
                streamer.main()
            post.assert_not_called()

    def test_panel_does_not_start_existing_stream(self):
        with patch.object(sys, "argv", ["streamer.py", "--panel"]), \
                patch.object(streamer, "load_settings", return_value={}), \
                patch.object(streamer, "server_running", return_value=True), \
                patch.object(streamer, "post_existing") as post, \
                patch.object(streamer.webbrowser, "open") as browser:
            streamer.main()
            post.assert_not_called()
            browser.assert_called_once_with(streamer.PANEL_URL)

    def test_runtime_check(self):
        streamer.check_installation()
