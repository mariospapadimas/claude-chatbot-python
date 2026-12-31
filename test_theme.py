import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

import customtkinter as ctk


class ThemeTest(unittest.TestCase):
    def test_existing_controls_follow_both_modes(self):
        with patch("anthropic.Anthropic"), patch.object(ctk.CTk, "mainloop"):
            ui = runpy.run_path(str(Path(__file__).with_name("main.py")))
        self.addCleanup(ui["app"].destroy)

        send = ui["send_button"]
        selectors = (ui["theme_segmented"], ui["personas_segmented"])
        ui["prompt_entry"].insert(0, "unfinished draft")
        ui["personas_segmented"].set("Pirate")
        bubble = ui["add_bubble"]("partial", "bot")
        send.configure(state="disabled")

        for value, mode, index, accent, hover in [
            (None, "Light", 0, "#3A7EBF", "#325882"),
            (ui["dark"], "Dark", 1, "#1F6AA5", "#144870"),
            (ui["light"], "Light", 0, "#3A7EBF", "#325882"),
        ]:
            with self.subTest(value=value):
                if value is not None:
                    ui["change_theme"](value)
                self.assertEqual(ctk.get_appearance_mode(), mode)
                self.assertEqual(send.cget("fg_color")[index].upper(), accent)
                self.assertEqual(send.cget("hover_color")[index].upper(), hover)
                for control in selectors:
                    self.assertEqual(control.cget("selected_color")[index].upper(), accent)
                    self.assertEqual(control.cget("selected_hover_color")[index].upper(), hover)

        ui["add_to_bubble"](bubble, " reply")
        self.assertEqual(bubble.cget("text"), "partial reply")
        self.assertEqual(ui["prompt_entry"].get(), "unfinished draft")
        self.assertEqual(ui["personas_segmented"].get(), "Pirate")
        self.assertEqual(send.cget("state"), "disabled")
