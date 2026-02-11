"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Tuesday, February 3rd 2026, 7:53:21 am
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

from typing import Callable
from service.excell_service import ExcellWrite
from client.iknow_config_controller import IKnowConfigController
from service.iknow_service import IKnowSearch


class IknowController:
    def __init__(self):
        self._excel_read_path = ""
        self._excel_save_path = ""
        self._excel_save_name = ""
        self._movie_title_query = ""
        self.excel_service = ExcellWrite()
        self.configController = IKnowConfigController(config_path="iknow-config.ini")
        self.iknow_search = IKnowSearch()

    """ Function(s) """

    def clear(self):
        """Safely close the iknow_search browser if it was started."""
        search = getattr(self, "iknow_search", None)
        chrome = getattr(search, "chrome", None) if search is not None else None
        if chrome is not None:
            try:
                chrome.quit()
            except Exception:
                # Best-effort cleanup; ignore errors on shutdown
                pass

    def select_excel_read_path(self, selected_path: str):
        """Set the path to the Excel file to read."""
        self._excel_read_path = selected_path

    def select_excel_save_path(self, selected_path: str):
        """Set the directory path where the Excel file will be saved."""
        self._excel_save_path = selected_path

    def set_excel_save_name(self, filename: str):
        """Set the output filename for the Excel file."""
        if filename:
            self._excel_save_name = filename
        else:
            self._excel_save_name = ""

    def set_movie_title_query(self, query: str):
        """Set the movie title query string."""
        self._movie_title_query = query

    def get_screenshot_bbox(self) -> tuple[int, int, int, int] | None:
        """Get the screenshot bounding box coordinates from config."""
        config = self.configController.read_configuration()
        bbox_str = config.screenshot_bbox.strip().removeprefix("(").removesuffix(")")
        try:
            parts = [int(part.strip()) for part in bbox_str.split(",")]
            if len(parts) == 4:
                return (parts[0], parts[1], parts[2], parts[3])
        except (ValueError, AttributeError):
            print(f"Invalid bbox format in config: {config.screenshot_bbox}")
        return None

    def on_click_process(
        self,
        on_step_start: Callable[[str], None] | None = None,
        on_step_complete: Callable[[str, float], None] | None = None,
    ):
        """Process the Excel file with the movie title query."""
        # TODO: Implement the actual processing logic
        # This is a placeholder for the actual implementation
        if on_step_start:
            on_step_start("process")

        # Process the Excel file here
        # For now, just a placeholder
        print(f"Processing Excel file: {self._excel_read_path}")
        print(f"Save path: {self._excel_save_path}")
        print(f"Save name: {self._excel_save_name}")
        print(f"Movie title query: {self._movie_title_query}")

        configuration = self.configController.read_configuration()
        self.iknow_search.start(
            read_iknow_path=self._excel_read_path,
            output_save_path=self._excel_save_path,
            output_save_name=self._excel_save_name,
            start_date_column=configuration.start_date_column,
            end_date_column=configuration.end_date_column,
            movie_name_query=self._movie_title_query,
        )
        if on_step_complete:
            on_step_complete("process", 0.0)
