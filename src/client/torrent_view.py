"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Tuesday, January 27th 2026, 11:55:39 pm
Author: Jeremy Park (Jaemin Park)

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are
met:

1. Redistributions of source code must retain the above copyright notice,
this list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright
notice, this list of conditions and the following disclaimer in the
documentation and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its
contributors may be used to endorse or promote products derived from this
software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS AS
IS AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO,
THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR
CONTRIBUTORS BE
LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF
THE POSSIBILITY OF SUCH DAMAGE.

HISTORY:
Date      	By	Comments
----------	---	----------------------------------------------------------
"""

import threading
from tkinter import ttk
from tkinter.ttk import Frame
from client.torrent_config_view import ConfigureWindow
from client.ui.process_status import ProcessStatusView
from .ui.labeled_entry import LabeledEntry
from .torrent_controller import TorrentController
from .ui.path_selector import PathSelector

SEPARATOR_PAD_Y = 20


class TorrentView(Frame):
    def __init__(self, master) -> None:
        super().__init__(master=master)
        self.controller = TorrentController()
        self.upload_path_selector = PathSelector(self, label="Upload directory", on_change=self.controller.select_upload_path)
        self.output_path_selector = PathSelector(self, label="Output directory", on_change=self.controller.select_output_path)
        self.output_file_name_entry = LabeledEntry(self, label="Output name")
        self.existing_xlsx_path_selector = PathSelector(
            self, label="Existing xlsx directory (for filtering)", on_change=self.controller.set_existing_xlsx_path
        )
        self.configure_button = ttk.Button(self, text="⚙️", command=self.open_configuration_window)
        self.start_button = ttk.Button(self, text="Start", command=self.start_button_clicked)
        self.process_status = ProcessStatusView(self, steps=["clear", "upload", "process", "download", "parse", "write xlsx"])

        self.configure_hierarchy()

    def configure_hierarchy(self):
        self.upload_path_selector.grid(row=0, column=0, sticky="w")
        self.output_path_selector.grid(row=1, column=0, sticky="w")
        self.output_file_name_entry.grid(row=2, column=0, sticky="w")
        self.existing_xlsx_path_selector.grid(row=4, column=0, sticky="w")
        self.process_status.grid(row=5, column=0, sticky="w", pady=SEPARATOR_PAD_Y)
        self.configure_button.grid(row=7, column=0, sticky="e")
        self.start_button.grid(row=7, column=1, sticky="e")

    def open_configuration_window(self):
        window = ConfigureWindow(self, controller=self.controller.configController)
        window.center_window()

    def start_button_clicked(self):
        self.process_status.reset()
        self.controller.select_upload_path(self.upload_path_selector.get())
        self.controller.select_output_path(self.output_path_selector.get())
        self.controller.select_output_filename(self.output_file_name_entry.get())
        self.controller.set_existing_xlsx_path(self.existing_xlsx_path_selector.get())
        self.process_status.reset()
        self.start_button.config(state="disabled")
        thread = threading.Thread(target=self._run_process_in_background, daemon=True)
        thread.start()

    def _run_process_in_background(self):
        """Run the process in a background thread"""
        self.controller.on_click_startButton(on_step_start=self._schedule_step_start, on_step_complete=self._schedule_step_complete)
        self.after(0, lambda: self.start_button.config(state="normal"))

    def _schedule_step_start(self, step: str):
        """Schedule step start update on main thread"""
        self.after(0, lambda: self.handle_step_start(step))

    def _schedule_step_complete(self, step: str, elapsed_time: float):
        """Schedule step complete update on main thread"""
        self.after(0, lambda: self.handle_step_complete(step, elapsed_time))

    def handle_step_start(self, step: str):
        """Callback when a step starts"""
        self.process_status.start_step(step)

    def handle_step_complete(self, step: str, elapsed_time: float):
        """Callback when a step completes"""
        self.process_status.complete_step(step, elapsed_time)
