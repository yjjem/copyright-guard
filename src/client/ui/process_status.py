"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Friday, January 30th 2026, 9:04:04 pm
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
from enum import Enum
from typing import Optional


class ProcessStatus(Enum):
    """Status of a process step"""

    PENDING = "pending"  # Not yet processed (gray/dark)
    RUNNING = "running"  # Currently running (light green)
    COMPLETED = "completed"  # Finished (gray/dark)


class ProcessStatusView(ttk.Frame):
    """UI component for displaying process status with indicators and elapsed time"""

    def __init__(self, master, steps: list[str], *, indicator_size: int = 12, spacing: int = 4):
        """
        Initialize the process status view.

        Args:
            master: Parent widget
            steps: List of step names to display
            indicator_size: Size of the status indicator circle in pixels
            spacing: Vertical spacing between steps
        """
        super().__init__(master)
        self.steps = steps
        self.indicator_size = indicator_size
        self.spacing = spacing

        # Track status and elapsed time for each step
        self.step_status: dict[str, ProcessStatus] = {step: ProcessStatus.PENDING for step in steps}
        self.step_times: dict[str, Optional[float]] = {step: None for step in steps}

        # Store widget references
        self.step_widgets: dict[str, dict] = {}

        self._create_ui()

    def _create_ui(self):
        """Create the UI components for all steps"""
        # Get the background color from the ttk style to match the frame
        style = ttk.Style()
        bg_color = style.lookup("TFrame", "background")
        if not bg_color:
            # Try to get from the master widget if it's a tk widget
            try:
                if hasattr(self.master, "cget"):
                    bg_color = self.master.cget("background")
                else:
                    bg_color = "SystemButtonFace"  # Default system color
            except Exception:
                bg_color = "SystemButtonFace"  # Default system color

        for idx, step in enumerate(self.steps):
            step_frame = ttk.Frame(self)
            step_frame.grid(row=idx, column=0, sticky="w", pady=self.spacing)

            # Status indicator (circle) using Canvas
            canvas = tk.Canvas(
                step_frame,
                width=self.indicator_size + 4,
                height=self.indicator_size + 4,
                highlightthickness=0,
                bg=bg_color,
            )
            canvas.grid(row=0, column=0, padx=(0, 8))

            # Step label
            label = ttk.Label(step_frame, text=step)
            label.grid(row=0, column=1, sticky="w", padx=(0, 10))

            # Elapsed time label
            time_label = ttk.Label(step_frame, text="", foreground="gray")
            time_label.grid(row=0, column=2, sticky="w")

            # Store widget references
            self.step_widgets[step] = {"canvas": canvas, "label": label, "time_label": time_label, "frame": step_frame}

            # Draw initial status indicator (pending - gray/dark)
            self._draw_indicator(canvas, ProcessStatus.PENDING)

    def _draw_indicator(self, canvas: tk.Canvas, status: ProcessStatus):
        """Draw the status indicator circle with appropriate color"""
        canvas.delete("all")

        center_x = (self.indicator_size + 4) // 2
        center_y = (self.indicator_size + 4) // 2
        radius = self.indicator_size // 2

        if status == ProcessStatus.RUNNING or status == ProcessStatus.COMPLETED:
            # Light green for running and completed
            color = "#90EE90"  # Light green
        else:
            # Gray/dark for pending
            color = "#808080"  # Gray

        canvas.create_oval(center_x - radius, center_y - radius, center_x + radius, center_y + radius, fill=color, outline=color, width=1)

    def _format_time(self, seconds: float) -> str:
        """Format elapsed time in a readable format"""
        if seconds < 1:
            return f"{seconds * 1000:.0f}ms"
        elif seconds < 60:
            return f"{seconds:.1f}s"
        else:
            minutes = int(seconds // 60)
            secs = seconds % 60
            return f"{minutes}m {secs:.1f}s"

    def set_step_status(self, step: str, status: ProcessStatus):
        """
        Update the status of a specific step.

        Args:
            step: Name of the step to update
            status: New status for the step
        """
        if step not in self.step_widgets:
            raise ValueError(f"Step '{step}' not found in process steps")

        self.step_status[step] = status
        canvas = self.step_widgets[step]["canvas"]
        self._draw_indicator(canvas, status)

    def set_step_time(self, step: str, elapsed_time: float):
        """
        Update the elapsed time for a specific step.

        Args:
            step: Name of the step to update
            elapsed_time: Elapsed time in seconds
        """
        if step not in self.step_widgets:
            raise ValueError(f"Step '{step}' not found in process steps")

        self.step_times[step] = elapsed_time
        time_label = self.step_widgets[step]["time_label"]
        time_label.config(text=self._format_time(elapsed_time))

    def start_step(self, step: str):
        """Mark a step as running"""
        self.set_step_status(step, ProcessStatus.RUNNING)

    def complete_step(self, step: str, elapsed_time: Optional[float] = None):
        """
        Mark a step as completed.

        Args:
            step: Name of the step to complete
            elapsed_time: Optional elapsed time in seconds
        """
        self.set_step_status(step, ProcessStatus.COMPLETED)
        if elapsed_time is not None:
            self.set_step_time(step, elapsed_time)

    def reset(self):
        """Reset all steps to pending status"""
        for step in self.steps:
            self.step_status[step] = ProcessStatus.PENDING
            self.step_times[step] = None
            canvas = self.step_widgets[step]["canvas"]
            time_label = self.step_widgets[step]["time_label"]
            self._draw_indicator(canvas, ProcessStatus.PENDING)
            time_label.config(text="")
