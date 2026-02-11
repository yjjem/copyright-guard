"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Monday, February 2nd 2026, 10:14:31 pm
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

from typing import Literal

from client.domain.rect import Rect

# Try to import OpenCV; if unavailable (e.g. in some frozen builds), degrade gracefully.
try:  # pragma: no cover - debug-mode friendly guard
    import cv2  # type: ignore[import]
except Exception:  # ModuleNotFoundError in frozen app when cv2 not bundled
    cv2 = None  # type: ignore[assignment]


colormap = {
    "green": (0, 255, 0),
    "red": (0, 0, 255),
    "blue": (255, 0, 0),
    "orange": (0, 128, 255),
    "gray": (64, 64, 64),
}


class ImageEditer:
    def __init__(self) -> None:
        pass

    def stroke(
        self,
        image_url,
        date_rect: Rect,
        row_rect: Rect,
        color: Literal["green", "red", "blue", "orange", "gray"] = "red",
        padding=3,
        thickness=2,
    ):
        if cv2 is None:
            # OpenCV not available; signal clearly instead of crashing on import
            raise RuntimeError("OpenCV (cv2) is not available; image editing features are disabled in this build.")

        image = cv2.imread(image_url)
        date_stroked = cv2.rectangle(
            image,
            date_rect.top_leading_point(padding=padding),
            date_rect.bottom_trailing_point(padding=padding),
            color=colormap[color],
            thickness=thickness,
        )
        return cv2.rectangle(
            date_stroked,
            row_rect.top_leading_point(padding=padding),
            row_rect.bottom_trailing_point(padding=padding),
            color=colormap[color],
            thickness=thickness,
        )
