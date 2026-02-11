"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Thursday, February 5th 2026, 10:55:17 pm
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
class WhoisLocationConfiguration:
    ip_read_column: str
    write_address_column: str
    to_excell_ip_column: str
    batch_size: str


class WhoisLocationConfigController:
    def __init__(self, config_path: str = "whois-location-config.ini") -> None:
        self.config_parser = ConfigParser()
        self.config_path = os.path.abspath(config_path)
        if not os.path.exists(self.config_path):
            self._initialize_config()

    def _initialize_config(self):
        """Initialize the config file with default values."""
        default_config = self.config_parser["DEFAULT"]
        default_config["ip_read_column"] = "1"
        default_config["write_address_column"] = "2"
        default_config["to_excell_ip_column"] = "3"
        default_config["batch_size"] = "3"
        with open(self.config_path, "w") as configfile:
            self.config_parser.write(configfile)

    @performance_timer()
    def read_configuration(self) -> WhoisLocationConfiguration:
        self.config_parser.read(self.config_path)
        default_config = self.config_parser["DEFAULT"]
        saved_config = WhoisLocationConfiguration(
            ip_read_column=default_config.get("ip_read_column", "1"),
            write_address_column=default_config.get("write_address_column", "2"),
            to_excell_ip_column=default_config.get("to_excell_ip_column", "3"),
            batch_size=default_config.get("batch_size", "3"),
        )
        return saved_config

    @performance_timer()
    def save(self, configuration: WhoisLocationConfiguration):
        default_config = self.config_parser["DEFAULT"]
        default_config["ip_read_column"] = configuration.ip_read_column
        default_config["write_address_column"] = configuration.write_address_column
        default_config["to_excell_ip_column"] = configuration.to_excell_ip_column
        default_config["batch_size"] = configuration.batch_size
        with open(self.config_path, "w") as configfile:
            self.config_parser.write(configfile)

    @performance_timer()
    def save_configuration(self, configuration: WhoisLocationConfiguration):
        """Alias for save method to match other config controller interfaces."""
        self.save(configuration)

    @performance_timer()
    def reset_configuration(self):
        default_configuration = WhoisLocationConfiguration(
            ip_read_column="1",
            write_address_column="2",
            to_excell_ip_column="3",
            batch_size="3",
        )
        self.save(default_configuration)
