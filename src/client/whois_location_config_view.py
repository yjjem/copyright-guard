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

from tkinter import Button, Entry, Label, StringVar, Toplevel
from client.whois_location_config_controller import WhoisLocationConfiguration, WhoisLocationConfigController


class ConfigureWindow(Toplevel):
    def __init__(self, master, controller: WhoisLocationConfigController):
        super().__init__(master)
        self.controller = controller
        self.title("Whois Location Configuration")
        self.resizable(False, False)

        ENTRY_WIDTH = 40
        ENTRY_PADDING = 10

        self.ip_read_column_var = StringVar(self)
        self.ip_read_column_label = Label(self, text="MyLocation ip column")
        self.ip_read_column_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.ip_read_column_var)

        self.write_address_column_var = StringVar(self)
        self.write_address_column_label = Label(self, text="Output address column")
        self.write_address_column_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.write_address_column_var)

        self.to_excell_ip_column_var = StringVar(self)
        self.to_excell_ip_column_label = Label(self, text="IP Excell ip column")
        self.to_excell_ip_column_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.to_excell_ip_column_var)

        self.batch_size_var = StringVar(self)
        self.batch_size_label = Label(self, text="Batch size (parallel windows)")
        self.batch_size_entry = Entry(self, width=ENTRY_WIDTH, textvariable=self.batch_size_var)

        self.reset_button = Button(self, text="Reset", command=self.reset_button_clicked)
        self.save_button = Button(self, text="Save", command=self.save_button_clicked)

        self.ip_read_column_label.grid(row=0, column=0, sticky="w", padx=10, pady=5)
        self.ip_read_column_entry.grid(row=0, column=1, padx=ENTRY_PADDING)
        self.to_excell_ip_column_label.grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.to_excell_ip_column_entry.grid(row=1, column=1, padx=ENTRY_PADDING)
        self.write_address_column_label.grid(row=2, column=0, sticky="w", padx=10, pady=5)
        self.write_address_column_entry.grid(row=2, column=1, padx=ENTRY_PADDING)
        self.batch_size_label.grid(row=3, column=0, sticky="w", padx=10, pady=5)
        self.batch_size_entry.grid(row=3, column=1, padx=ENTRY_PADDING)
        self.reset_button.grid(row=4, column=0, sticky="e", padx=10, pady=10)
        self.save_button.grid(row=4, column=1, sticky="e", padx=10, pady=10)

        self.fill_configuration()

    def fill_configuration(self):
        configuration = self.controller.read_configuration()
        self.ip_read_column_var.set(configuration.ip_read_column)
        self.write_address_column_var.set(configuration.write_address_column)
        self.to_excell_ip_column_var.set(configuration.to_excell_ip_column)
        self.batch_size_var.set(configuration.batch_size)

    def center_window(self):
        self.master.update()
        width = self.winfo_screenwidth()
        height = self.winfo_screenheight()
        x = self.master.winfo_rootx()
        y = self.master.winfo_rooty()
        self.geometry("%dx%d+%d+%d" % (width, height, x, y))

    def save_button_clicked(self):
        configuration = WhoisLocationConfiguration(
            ip_read_column=self.ip_read_column_entry.get(),
            write_address_column=self.write_address_column_entry.get(),
            to_excell_ip_column=self.to_excell_ip_column_entry.get(),
            batch_size=self.batch_size_entry.get(),
        )
        self.controller.save(configuration=configuration)
        self.destroy()

    def reset_button_clicked(self):
        self.controller.reset_configuration()
        self.fill_configuration()
