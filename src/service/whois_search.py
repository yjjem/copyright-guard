"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Friday, February 6th 2026, 1:32:34 am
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

import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

RED_STROKE_SCRIPT = "arguments[0].style.outline = '2px solid red';"


class WhoisSearch:
    def __init__(self) -> None:
        options = ChromeOptions()
        options.add_argument("--lang=ko_KR")
        options.add_argument("--no-proxy-server")
        options.add_argument("--proxy-bypass-list=*")
        options.add_argument("--disable-blink-features=AutomationControlled")
        if os.name != "posix":
            options.binary_location = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        driver = webdriver.Chrome(options=options)
        self.original_tab = driver.current_window_handle
        self.chrome = driver

    def prepare(self):
        self.chrome.get("https://xn--c79as89aj0e29b77z.xn--3e0b707e/kor/whois/whois.jsp")
        self.chrome.set_window_size(900, 1080)

    def search(self, ip: str, save_name, delay) -> tuple[bool, str | None]:
        try:
            self.chrome.refresh()
            all_tabs = self.chrome.window_handles
            if len(all_tabs) > 1:
                self.chrome.switch_to.window(self.original_tab)
            self.chrome.refresh()
            self.query_ip(ip)
            self.stroke_isp()
            time.sleep(delay)
            self.chrome.save_screenshot(save_name)
            return (True, None)
        except Exception as e:
            print(f"Whois search error: {type(e).__name__}: {e}")
            return (False, str(e))

    def query_ip(self, ip: str):
        try:
            WebDriverWait(self.chrome, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, "#sWord")))
            search_bar = self.chrome.find_element(By.CSS_SELECTOR, "#sWord")
            search_bar.clear()
            search_bar.send_keys(ip)

            selector = "#whois_form > table > thead > tr > td:nth-child(3) > a"
            WebDriverWait(self.chrome, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
            button = self.chrome.find_element(By.CSS_SELECTOR, selector)
            button.click()
        except Exception:
            raise

    def stroke_isp(self):
        try:
            print("try to switch whois frame")
            # WebDriverWait(self.chrome, 20).until(
            #     EC.frame_to_be_available_and_switch_to_it((By.ID, "frm"))
            # )
            self.chrome.switch_to.frame(0)
            print("switch complete")

            WebDriverWait(self.chrome, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "pre a")))
            kor_isp_icon = self.chrome.find_element(By.CSS_SELECTOR, "pre a")
            kor_isp_icon.click()
            time.sleep(1)
            WebDriverWait(self.chrome, 10).until(EC.visibility_of_element_located((By.ID, "kor_isp_contact")))
            contact = self.chrome.find_element(By.ID, "kor_isp_contact")
            self.chrome.execute_script(RED_STROKE_SCRIPT, contact)

            def is_stroked(driver):
                try:
                    """arguments[0].style.outline = '2px solid red';"""
                    element = driver.find_element(By.ID, "kor_isp_contact")
                    color = element.value_of_css_property("outline")
                    print(f"waiting to turn : {color} -> to red...")
                    return "solid" in color
                except Exception:
                    return False

            WebDriverWait(self.chrome, 15).until(is_stroked)
            print("stroked!!")

        except Exception as e:
            print(f"Whois stroke_isp error: {type(e).__name__}: {e}")
        finally:
            self.chrome.switch_to.default_content()

    def close(self):
        """Close the webdriver."""
        if self.chrome:
            self.chrome.quit()
