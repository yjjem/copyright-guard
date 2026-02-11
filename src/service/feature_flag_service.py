"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Wednesday, February 4th 2026, 9:54:39 pm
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
import os
import platform
import uuid
from supabase import create_client
from datetime import datetime, timezone

url = "https://wytizhulgodkbpttjndf.supabase.co"
key = "sb_publishable_WaPYZDMKVz5UHwp5QOhU_A_NvlyImIl"

supabase = create_client(url, key)
configuration_path = os.path.abspath("appid.ini")


def is_first_time() -> bool:
    config_parser = ConfigParser()
    config_parser.read(configuration_path)
    default_config = config_parser["DEFAULT"]
    isFirsttime = not default_config["application_identifier"]
    print(isFirsttime)
    return isFirsttime


def write_acess_log():
    now_utc = datetime.now(timezone.utc).isoformat()
    log_data = {
        "created_at": now_utc,
        "host_name": platform.node() + "--" + os.getlogin(),
        "application_identifier": get_client_id(),
    }
    supabase.table("app_access_log").insert(log_data).execute()


def _initialize_configuration(configuration_path):
    config_parser = ConfigParser()
    default_config = config_parser["DEFAULT"]
    default_config["application_identifier"] = str(uuid.uuid4())
    with open(configuration_path, "w") as configfile:
        config_parser.write(configfile)


def get_client_id():
    config_parser = ConfigParser()
    config_parser.read(configuration_path)
    default_config = config_parser["DEFAULT"]
    return default_config["application_identifier"]


def is_app_enabled() -> bool:
    if is_first_time():
        _initialize_configuration(configuration_path)
    client_id = get_client_id()
    write_acess_log()
    res = supabase.table("app_control").select("isAllowed").eq("client_id", client_id).single().execute()
    res_isAllowed = res.data["isAllowed"]
    if res_isAllowed is None:
        return False
    return res_isAllowed
