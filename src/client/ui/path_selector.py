"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Wednesday, January 28th 2026, 12:22:25 am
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

import tkinter as tk
from tkinter import ttk
from tkinter.filedialog import askdirectory, askopenfilename
from typing import Callable


class PathSelector(ttk.Frame):
    def __init__(
        self,
        master,
        *,
        label: str,
        on_change: Callable[[str], None] | None = None,
        width: int = 40,
        labelWidth: int = 120,
        is_file: bool = False,
    ):
        super().__init__(master)
        self.var = tk.StringVar()
        self.on_change = on_change
        self.is_file_selector = is_file
        self.columnconfigure(0, minsize=labelWidth)
        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, minsize=60)
        ttk.Label(self, text=label).grid(row=0, column=0, sticky="w")
        ttk.Entry(self, textvariable=self.var, width=width).grid(row=0, column=1, sticky="we")
        ttk.Button(self, text="선택", command=self._select).grid(row=0, column=2, sticky="e")

    def _select(self):
        if self.is_file_selector:
            path = askopenfilename()
        else:
            path = askdirectory()
        if path:
            self.set(path)
            if self.on_change:
                self.on_change(path)

    # public API
    def get(self) -> str:
        return self.var.get()

    def set(self, value: str):
        self.var.set(value)
