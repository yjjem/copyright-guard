"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Thursday, February 5th 2026, 2:16:36 am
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

from tkinter import ttk
from tkinter.ttk import Frame

from client.ui.labeled_entry import LabeledEntry
from client.ui.path_selector import PathSelector
from client.whois_location_controller import WhoisLocationController
from client.whois_location_config_view import ConfigureWindow


class WhoisLocationView(Frame):
    def __init__(self, master) -> None:
        super().__init__(master=master)
        self.controller = WhoisLocationController()
        self.excel_file_selector = PathSelector(self, label="MyLocation", on_change=self.controller.select_excel_read_path, is_file=True)
        self.to_excell_file_selector = PathSelector(self, label="IP Excell", on_change=self.controller.select_to_excell_path, is_file=True)
        self.output_path_selector = PathSelector(self, label="Output directory", on_change=self.controller.select_output_path)
        self.excel_save_name_entry = LabeledEntry(self, label="Excel save name", on_change=self.controller.select_save_name)
        self.configure_button = ttk.Button(self, text="⚙️", command=self.open_configuration_window)
        self.start_button = ttk.Button(self, text="Start", command=self.start_button_clicked)
        self.configure_hierarchy()

    def configure_hierarchy(self):
        self.excel_file_selector.grid(row=0, column=0, sticky="w", pady=5)
        self.to_excell_file_selector.grid(row=1, column=0, sticky="w", pady=5)
        self.output_path_selector.grid(row=2, column=0, sticky="w", pady=5)
        self.excel_save_name_entry.grid(row=3, column=0, sticky="w", pady=5)
        self.configure_button.grid(row=4, column=0, sticky="e")
        self.start_button.grid(row=4, column=1, sticky="e", pady=10)

    def open_configuration_window(self):
        window = ConfigureWindow(self, controller=self.controller.configController)
        window.center_window()

    def start_button_clicked(self):
        self.controller.select_excel_read_path(self.excel_file_selector.get())
        self.controller.select_output_path(self.output_path_selector.get())
        self.controller.select_save_name(self.excel_save_name_entry.get())
        self.controller.select_to_excell_path(self.to_excell_file_selector.get())
        self.controller.start_button_clicked()
