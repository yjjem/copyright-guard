"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Tuesday, February 3rd 2026, 8:12:20 am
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
from client.iknow_config_controller import IKnowConfiguration, IKnowConfigController


class ConfigureWindow(Toplevel):
    def __init__(self, master, controller: IKnowConfigController):
        super().__init__(master)
        self.controller = controller
        self.title("IKnow Configuration")
        self.resizable(False, False)

        ENTRY_WIDTH = 40
        ENTRY_PADDING = 10

        self.screenshot_bbox_var = StringVar(self)
        self.screenshot_bbox_label = Label(self, text="Screenshot BBox (x, y, w, h)")
        self.screenshot_bbox_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.screenshot_bbox_var)

        self.start_date_var = StringVar(self)
        self.start_date_label = Label(self, text="Start date column")
        self.start_date_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.start_date_var)

        self.end_date_var = StringVar(self)
        self.end_date_label = Label(self, text="End date column")
        self.end_date_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.end_date_var)

        self.reset_button = Button(self, text="Reset", command=self.reset_button_clicked)
        self.save_button = Button(self, text="Save", command=self.save_button_clicked)

        self.screenshot_bbox_label.grid(row=0, column=0, sticky="w", padx=10, pady=5)
        self.screenshot_bbox_entry.grid(row=0, column=1, padx=ENTRY_PADDING)
        self.start_date_label.grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.start_date_entry.grid(row=1, column=1, padx=ENTRY_PADDING)
        self.end_date_label.grid(row=2, column=0, sticky="w", padx=10, pady=5)
        self.end_date_entry.grid(row=2, column=1, padx=ENTRY_PADDING)
        self.reset_button.grid(row=3, column=0, sticky="e", padx=10, pady=10)
        self.save_button.grid(row=3, column=1, sticky="e", padx=10, pady=10)

        self.fill_configuration()

    def fill_configuration(self):
        configuration = self.controller.read_configuration()
        self.screenshot_bbox_var.set(configuration.screenshot_bbox)
        self.start_date_var.set(configuration.start_date_column)
        self.end_date_var.set(configuration.end_date_column)

    def center_window(self):
        self.master.update()
        width = self.winfo_screenwidth()
        height = self.winfo_screenheight()
        x = self.master.winfo_rootx()
        y = self.master.winfo_rooty()
        self.geometry("%dx%d+%d+%d" % (width, height, x, y))

    def save_button_clicked(self):
        configuration = IKnowConfiguration(
            screenshot_bbox=self.screenshot_bbox_entry.get(),
        )
        self.controller.save(configuration=configuration)
        self.destroy()

    def reset_button_clicked(self):
        self.controller.reset_configuration()
        self.fill_configuration()
