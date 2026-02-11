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

from pathlib import Path
from PIL import ImageGrab, Image


class ScreenshotService:
    def __init__(self) -> None:
        pass

    def save_screenshot(
        self,
        image_save_path: Path,
        bbox: tuple[int, int, int, int] | None = None,
    ) -> bool:
        try:
            if bbox is None:
                bbox = (419, 80, 419 + 2037, 80 + 1634)
            print(image_save_path)
            screenshot = ImageGrab.grab(bbox=bbox)
            screenshot.save(image_save_path)
            print(image_save_path)
            return True
        except Exception as e:
            print(f"Error saving screenshot: {e}")
            return False

    def save_image(
        self,
        image: Image.Image,
        image_save_path: Path,
    ) -> bool:
        try:
            print(image_save_path)
            image.save(image_save_path)
            print(image_save_path)
            return True
        except Exception as e:
            print(f"Error saving image: {e}")
            return False
