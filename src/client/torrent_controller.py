"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Wednesday, January 28th 2026, 12:03:01 am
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

import asyncio
import datetime
import os
from typing import Callable

try:
    import cv2
except Exception:
    cv2 = None  # type: ignore[assignment]

from client.domain.detected_row import DetectedRow
from client.domain.rect import Rect
from client.torrent_config_controller import TorrentConfigController
from service.google_cloud_service import GoogleCloudService, ParsedDocument
from service.excell_service import ExcellWrite
from service.image_editer import ImageEditer
from utility.elapsed_time import Timer, performance_timer


class TorrentController:
    def __init__(self):
        self._upload_path = ""
        self._output_path = ""
        # When empty, we'll fall back to using datetime.now() as the output name.
        self._output_filename = ""
        self._current_output_folder = ""
        self._upload_extention = ".jpg"
        self._existing_xlsx_path = ""
        self.configController = TorrentConfigController(config_path="run-config.ini")
        self.service = GoogleCloudService(configuraiton=self.configController.read_configuration())
        self.image_editer = ImageEditer()
        self.excel_writer = ExcellWrite()

    """ Function(s) """

    def select_upload_path(self, selected_path: str):
        self._upload_path = selected_path

    def select_output_path(self, selected_path: str):
        self._output_path = selected_path

    def select_output_filename(self, filename: str):
        """Set the output filename for xlsx file."""
        if filename:
            if not filename.endswith(".xlsx"):
                filename = f"{filename}.xlsx"
            self._output_filename = filename
        else:
            # Empty string means "no explicit name", so on_click_startButton
            # will use the current datetime string instead.
            self._output_filename = ""

    def set_existing_xlsx_path(self, path: str):
        """Set the path to directory containing existing xlsx files for filtering."""
        self._existing_xlsx_path = path

    def on_click_startButton(
        self,
        on_step_start: Callable[[str], None] | None = None,
        on_step_complete: Callable[[str, float], None] | None = None,
    ):
        config = self.configController.read_configuration()

        if on_step_start:
            on_step_start("clear")
        with Timer() as process_timer:
            clear_input_result = self.service.clear_all(prefix="input/")
            clear_output_result = self.service.clear_all(prefix="output/")
        if clear_input_result and clear_output_result and on_step_complete:
            on_step_complete("clear", process_timer.elapsed)

        first_element = os.listdir(self._upload_path)[0]
        first_filename = os.path.abspath(first_element)
        self._upload_extention = first_filename.rsplit(".")[-1]
        print(f"EXTENSION is {self._upload_extention}")
        if on_step_start:
            on_step_start("upload")
        with Timer() as upload_timer:
            upload_result = self.service.upload_contents_batched(
                upload_path=self._upload_path,
                bucket_name=config.bucket_name,
                project_id=config.project_id,
            )
        if upload_result and on_step_complete:
            on_step_complete("upload", upload_timer.elapsed)

        # Step 2: Process
        if on_step_start:
            on_step_start("process")
        with Timer() as process_timer:
            process_result = asyncio.run(self.service.process_contents_batched())
        if process_result and on_step_complete:
            on_step_complete("process", process_timer.elapsed)

        # Step 3: Parse (if needed)
        if on_step_start:
            on_step_start("download")
        with Timer() as download_timer:
            download_results = self.service.download_results()
        if on_step_complete:
            on_step_complete("download", download_timer.elapsed)

        if on_step_start:
            on_step_start("parse")
            with Timer() as parse_timer:
                parse_results: list[ParsedDocument] = self.service.parse_documents(download_results)
            if on_step_complete:
                on_step_complete("parse", parse_timer.elapsed)

        if on_step_start:
            on_step_start("write xlsx")
        with Timer() as write_timer:
            now = datetime.datetime.now()
            today_string = now.strftime("%Y-%m-%d %H:%M:%S")
            # Determine a folder name from the given filename (without extension) or from the current datetime.
            if self._output_filename:
                base_name = self._output_filename[:-5] if self._output_filename.endswith(".xlsx") else self._output_filename
            else:
                base_name = today_string

            # Create a folder under the selected output path, and store both xlsx and images there.
            self._current_output_folder = os.path.join(self._output_path, base_name)
            output_filename = f"{base_name}.xlsx"

            write_result = self.excel_writer.write_xlsx(
                parsed_documents=parse_results,
                output_path=self._current_output_folder,
                filename=output_filename,
                existing_xlsx_path=self._existing_xlsx_path if self._existing_xlsx_path else None,
                on_complete=self.generate_images,
            )
        if write_result and on_step_complete:
            on_step_complete("write xlsx", write_timer.elapsed)

    @performance_timer()
    def generate_images(self, rows: [DetectedRow]):
        config = self.configController.read_configuration()
        date_rect = Rect.from_config_string(config.date_rect)
        for idx, row in enumerate(rows):
            file_name = os.path.join(self._upload_path, row.file_name)
            file_url = file_name + f".{self._upload_extention}"
            stroked_image = self.image_editer.stroke(image_url=file_url, date_rect=date_rect, row_rect=row.rect)

            # Use a dedicated subdirectory for image outputs inside the current output folder.
            base_output_folder = self._current_output_folder or self._output_path
            images_folder = os.path.join(base_output_folder, "images")
            if not os.path.exists(images_folder):
                os.makedirs(images_folder, exist_ok=True)

            output_url = os.path.join(images_folder, f"{idx + 1}.jpg")
            if cv2 is None:
                raise RuntimeError("OpenCV (cv2) is not available in this build; cannot save images.")
            cv2.imwrite(output_url, stroked_image)
