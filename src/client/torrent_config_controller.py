"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Thursday, January 29th 2026, 11:52:08 pm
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
class AppConfiguration:
    location: str
    processor_id: str
    project_id: str
    bucket_name: str
    date_rect: str
    table_rect: str
    file_step: str


class TorrentConfigController:
    def __init__(self, config_path: str) -> None:
        self.config_parser = ConfigParser()
        self.config_path = os.path.abspath(config_path)

    @performance_timer()
    def read_configuration(self) -> AppConfiguration:
        self.config_parser.read(self.config_path)
        default_config = self.config_parser["DEFAULT"]
        savedConfig = AppConfiguration(
            location=default_config["location"],
            processor_id=default_config["processor_id"],
            project_id=default_config["project_id"],
            bucket_name=default_config["bucket_name"],
            date_rect=default_config["daterect"],
            table_rect=default_config["tablerect"],
            file_step=default_config["filestep"],
        )
        return savedConfig

    @performance_timer()
    def save_configuration(self, configuration: AppConfiguration):
        default_config = self.config_parser["DEFAULT"]
        default_config["location"] = configuration.location
        default_config["processor_id"] = configuration.processor_id
        default_config["project_id"] = configuration.project_id
        default_config["bucket_name"] = configuration.bucket_name
        default_config["daterect"] = configuration.date_rect
        default_config["tablerect"] = configuration.table_rect
        default_config["filestep"] = configuration.file_step
        with open(self.config_path, "w") as configfile:
            self.config_parser.write(configfile)

    @performance_timer()
    def reset_configuration(self):
        default_configuration = AppConfiguration(
            location="us",
            processor_id="",
            project_id="",
            bucket_name="",
            date_rect="(0, 0, 0, 0)",
            table_rect="(0, 0, 0, 0)",
            file_step="8",
        )
        self.save_configuration(default_configuration)
