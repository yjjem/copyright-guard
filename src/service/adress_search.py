"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Friday, February 6th 2026, 1:32:47 am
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
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class AddressSearch:
    def __init__(self) -> None:
        options = webdriver.ChromeOptions()
        if os.name != "posix":
            options.binary_location = "C:/Program Files/Google/Chrome/Application/chrome.exe"
        options.add_argument("--no-proxy-server")
        options.add_argument("--proxy-bypass-list=*")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        self.driver = webdriver.Chrome(options=options)

    def prepare(self):
        self.driver.get("http://127.0.0.1:5000")
        self.driver.execute_script('document.body.style.zoom="125%"')
        self.driver.set_window_size(1300, 920)

    def search(self, address: str, savename, delay) -> tuple[bool, str | None]:
        try:
            SEARCH_SELECTOR = "body > div.info-container > div.search-container > input"
            SEARCH_BUTTON_SELECTOR = "body > div.info-container > div.search-container > button"

            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, SEARCH_SELECTOR)))
            search_bar = self.driver.find_element(By.CSS_SELECTOR, SEARCH_SELECTOR)
            search_bar.clear()
            search_bar.send_keys(address)

            WebDriverWait(self.driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, SEARCH_BUTTON_SELECTOR)))
            search_button = self.driver.find_element(By.CSS_SELECTOR, SEARCH_BUTTON_SELECTOR)
            search_button.click()
            """ -- MARK: UPDATED SUCCESS TRACKING """

            def is_green(driver):
                try:
                    element = driver.find_element(By.CSS_SELECTOR, "#status-box")
                    color = element.value_of_css_property("background-color")
                    return "127, 255, 0" in color
                except Exception:
                    return False

            WebDriverWait(self.driver, 30).until(is_green)

            # Screenshot after confirmation
            time.sleep(delay)
            self.driver.save_screenshot(savename)

            print(address, "True")
            return (True, None)
        except Exception as e:
            print(address, "False")
            print(f"Address search error: {type(e).__name__}: {e}")
            return (False, str(e))

    def close(self):
        """Close the webdriver."""
        if self.driver:
            self.driver.quit()
