"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Thursday, January 29th 2026, 11:18:17 pm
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

from tkinter import Button, Entry, Label, StringVar, Toplevel
from client.torrent_config_controller import AppConfiguration, TorrentConfigController


class ConfigureWindow(Toplevel):
    def __init__(self, master, controller: TorrentConfigController):
        super().__init__(master)
        self.controller = controller
        self.title("Configuration")
        self.resizable(False, False)

        ENTRY_WIDTH = 40
        ENTRY_PADDING = 10

        self.location_var = StringVar(self)
        self.processor_id_var = StringVar(self)
        self.project_id_var = StringVar(self)
        self.bucket_name_var = StringVar(self)
        self.date_rect_var = StringVar(self)
        self.table_rect_var = StringVar(self)
        self.filestep_var = StringVar(self)

        self.location_label = Label(self, text="Location")
        self.location_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.location_var)

        self.processor_id_label = Label(self, text="Processor ID")
        self.processor_id_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.processor_id_var)

        self.project_id_label = Label(self, text="Project ID")
        self.project_id_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.project_id_var)

        self.bucket_name_label = Label(self, text="Bucket Name")
        self.bucket_name_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.bucket_name_var)

        self.date_rect_label = Label(self, text="date_rect")
        self.date_rect_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.date_rect_var)

        self.table_rect_label = Label(self, text="table_rect")
        self.table_rect_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.table_rect_var)

        self.filestep_label = Label(self, text="filestep")
        self.filestep_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.filestep_var)

        self.reset_button = Button(self, text="Reset", command=self.reset_button_clicked)
        self.save_button = Button(self, text="Save", command=self.save_button_clicked)

        self.location_label.grid(row=0, column=0, sticky="w", padx=10, pady=5)
        self.location_entry.grid(row=0, column=1, padx=ENTRY_PADDING)
        self.processor_id_label.grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.processor_id_entry.grid(row=1, column=1, padx=ENTRY_PADDING)
        self.project_id_label.grid(row=2, column=0, sticky="w", padx=10, pady=5)
        self.project_id_entry.grid(row=2, column=1, padx=ENTRY_PADDING)
        self.bucket_name_label.grid(row=3, column=0, sticky="w", padx=10, pady=5)
        self.bucket_name_entry.grid(row=3, column=1, padx=ENTRY_PADDING)
        self.date_rect_label.grid(row=4, column=0, sticky="w", padx=10, pady=5)
        self.date_rect_entry.grid(row=4, column=1, padx=ENTRY_PADDING)
        self.table_rect_label.grid(row=5, column=0, sticky="w", padx=10, pady=5)
        self.table_rect_entry.grid(row=5, column=1, padx=ENTRY_PADDING)
        self.filestep_label.grid(row=6, column=0, sticky="w", padx=10, pady=5)
        self.filestep_entry.grid(row=6, column=1, padx=ENTRY_PADDING)
        self.reset_button.grid(row=7, column=0, sticky="e", padx=10, pady=10)
        self.save_button.grid(row=7, column=1, sticky="e", padx=10, pady=10)
        self.fill_configuration()

    def fill_configuration(self):
        configuration = self.controller.read_configuration()
        self.location_var.set(configuration.location)
        self.processor_id_var.set(configuration.processor_id)
        self.project_id_var.set(configuration.project_id)
        self.bucket_name_var.set(configuration.bucket_name)
        self.date_rect_var.set(configuration.date_rect)
        self.table_rect_var.set(configuration.table_rect)
        self.filestep_var.set(configuration.file_step)

    def center_window(self):
        self.master.update()
        width = self.winfo_screenwidth()
        height = self.winfo_screenheight()
        x = self.master.winfo_rootx()
        y = self.master.winfo_rooty()
        self.geometry("%dx%d+%d+%d" % (width, height, x, y))

    def save_button_clicked(self):
        configuration = AppConfiguration(
            location=self.location_var.get().strip(),
            processor_id=self.processor_id_var.get().strip(),
            project_id=self.project_id_var.get().strip(),
            bucket_name=self.bucket_name_var.get().strip(),
            date_rect=self.date_rect_var.get().strip(),
            table_rect=self.table_rect_var.get().strip(),
            file_step=self.filestep_var.get().strip(),
        )
        self.controller.save_configuration(configuration)
        self.destroy()

    def reset_button_clicked(self):
        self.controller.reset_configuration()
        self.fill_configuration()
