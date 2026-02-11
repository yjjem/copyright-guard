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

from flask import Flask, render_template, send_from_directory
from .feature_flag_service import supabase, get_client_id
import os

# Get the templates directory path (src/templates relative to this file)
_current_dir = os.path.dirname(os.path.abspath(__file__))
_src_dir = os.path.dirname(_current_dir)
_templates_dir = os.path.join(_src_dir, "templates")

app = Flask(__name__, template_folder=_templates_dir)

# Ensure templates are auto-reloaded
app.config["TEMPLATES_AUTO_RELOAD"] = True


@app.route("/")
def index():
    try:
        client_id = get_client_id()
        response = supabase.table("app_control").select("kako_appkey").eq("client_id", client_id).single().execute()
        row = response.data if isinstance(response.data, dict) else (response.data[0] if response.data else None)
        kakao_maps_appkey = (row or {}).get("kako_appkey", "").strip()
        print("CURRENT KAKAO MAPS APPKEY: ", kakao_maps_appkey)
        if not kakao_maps_appkey:
            return "Kakao appkey not found", 500
        return render_template("mapsearch.html", kakao_maps_appkey=kakao_maps_appkey)
    except Exception as e:
        print(f"Error rendering template: {e}")
        return f"Error: {str(e)}", 500


@app.route("/static/<path:path>")
def send_static(path):
    return send_from_directory("static", path)


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print(f"Templates directory: {app.template_folder}")
    print(f"Current directory: {os.getcwd()}")
    app.run(debug=False)
