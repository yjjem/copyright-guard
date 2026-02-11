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

from configparser import ConfigParser
from dataclasses import dataclass
import os
from utility.elapsed_time import performance_timer


@dataclass
class IKnowConfiguration:
    screenshot_bbox: str
    start_date_column: str
    end_date_column: str


class IKnowConfigController:
    def __init__(self, config_path: str = "iknow-config.ini") -> None:
        self.config_parser = ConfigParser()
        self.config_path = os.path.abspath(config_path)
        if not os.path.exists(self.config_path):
            self._initialize_config()

    def _initialize_config(self):
        """Initialize the config file with default values."""
        default_config = self.config_parser["DEFAULT"]
        default_config["screenshot_bbox"] = "(419, 80, 2456, 1714)"
        default_config["start_date_column"] = "2"
        default_config["end_date_column"] = "3"
        with open(self.config_path, "w") as configfile:
            self.config_parser.write(configfile)

    @performance_timer()
    def read_configuration(self) -> IKnowConfiguration:
        self.config_parser.read(self.config_path)
        default_config = self.config_parser["DEFAULT"]
        saved_config = IKnowConfiguration(
            screenshot_bbox=default_config.get("screenshot_bbox", "(419, 80, 2456, 1714)"),
            start_date_column=default_config.get("start_date_column", "2"),
            end_date_column=default_config.get("end_date_column", "3"),
        )
        return saved_config

    @performance_timer()
    def save(self, configuration: IKnowConfiguration):
        default_config = self.config_parser["DEFAULT"]
        default_config["screenshot_bbox"] = configuration.screenshot_bbox
        default_config["start_date_column"] = configuration.start_date_column
        default_config["end_date_column"] = configuration.end_date_column
        with open(self.config_path, "w") as configfile:
            self.config_parser.write(configfile)

    @performance_timer()
    def save_configuration(self, configuration: IKnowConfiguration):
        """Alias for save method to match torrent config controller interface."""
        self.save(configuration)

    @performance_timer()
    def reset_configuration(self):
        default_configuration = IKnowConfiguration(
            screenshot_bbox="(419, 80, 2456, 1714)",
            start_date_column="2",
            end_date_column="3",
        )
        self.save(default_configuration)
