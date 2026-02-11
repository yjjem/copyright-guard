"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Monday, February 2nd 2026, 8:50:24 pm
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

from dataclasses import dataclass


@dataclass
class Rect:
    x: int = 0
    y: int = 0
    w: int = 0
    h: int = 0

    def __new__(cls, *args, **kwargs):
        # If first argument is a string, parse it and create instance with parsed values
        if args and isinstance(args[0], str):
            parsed = cls.from_config_string(args[0])
            # Use object.__new__ to bypass dataclass __init__
            instance = object.__new__(cls)
            instance.x = parsed.x
            instance.y = parsed.y
            instance.w = parsed.w
            instance.h = parsed.h
            return instance
        elif args and len(args) == 4:
            # Allow tuple-like initialization: Rect(x, y, w, h)
            instance = object.__new__(cls)
            instance.x = args[0]
            instance.y = args[1]
            instance.w = args[2]
            instance.h = args[3]
            return instance
        else:
            # Default dataclass initialization
            return super().__new__(cls)

    def top_leading_point(self, padding: int = 0) -> tuple[int, int]:
        return (self.x - padding, self.y - padding)

    def bottom_trailing_point(self, padding: int = 0) -> tuple[int, int]:
        return (self.x + self.w + padding, self.y + self.h + padding)

    @property
    def midY(self) -> int:
        return self.h // 2

    @property
    def points(self) -> tuple[int, int, int, int]:
        return (self.x, self.y, self.x + self.w, self.y + self.h)

    @staticmethod
    def from_bbox(val: tuple[int, int, int, int]):
        return Rect(val[0], val[1], val[2] - val[0], val[3] - val[1])

    def containsY(self, checking_y) -> bool:
        return checking_y in range(self.y, self.y + self.h)

    @staticmethod
    def from_config_string(config_string: str):
        cleaned = config_string.strip().removeprefix("(").removesuffix(")")
        parts = [int(part.strip()) for part in cleaned.split(",")]
        if len(parts) != 4:
            raise ValueError(f"Expected 4 values in format '(x, y, w, h)', got: {config_string}")
        instance = object.__new__(Rect)
        instance.x = parts[0]
        instance.y = parts[1]
        instance.w = parts[2]
        instance.h = parts[3]
        return instance

    def includes(self, includedRect) -> bool:
        lhsp = self.points
        rhsp = includedRect.points
        return lhsp[0] < rhsp[0] and lhsp[1] < rhsp[1] and rhsp[2] < lhsp[2] and rhsp[3] < lhsp[3]
