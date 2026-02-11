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

import os
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from service.excell_service import ExcellWrite
from service.screenshot_service import ScreenshotService
from utility.elapsed_time import performance_timer

IKNOW_URL = "https://iknowwhatyoudownload.com/en/peer/"
WINDOWS_BASE_CHROME_INSTALLATION_PATH = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
DEFAULT_CONFIG_ARGUMENTS = [
    "--lang=ko-KR",
    "--no-proxy-server",
    "--proxy-bypass-list=*",
    "--disable-blink-features=AutomationControlled",
]


class IknowMovieNotFoundException(Exception):
    def __str__(self):
        return "NotFound"


class IKnowSearch:
    @dataclass
    class Output:
        index: int | None = None
        title: str | None = None
        start_date: str | None = None
        end_date: str | None = None
        tookScreenshot: bool | None = None
        error: str | None = None

    class Constants(str, Enum):
        SEARCH_BAR_SELECTOR = "#bs-example-navbar-collapse-1 > form > div > input"
        TABLE_ROWS = "#main > div > div > div > div:nth-child(5) > table > tbody > tr"
        ROW_XPATH = "//*[@id='main']/div/div/div/div[5]/table/tbody/tr"
        MAIN_CONTAINER_XPATH = "//*[@id='main']/div/div/div/div[5]/table/tbody"
        SCROLL_SCRIPT = "arguments[0].scrollIntoView({ behavior: 'instant', block: 'center' });"
        STROKE_RED = "arguments[0].style.border = '2px solid red';"

        @staticmethod
        def rowXpath(i: int) -> str:
            return f"{IKnowSearch.Constants.ROW_XPATH.value}[{i + 1}]"

        @staticmethod
        def titleForRow(i: int) -> str:
            return f"{IKnowSearch.Constants.ROW_XPATH.value}[{i + 1}]/td[4]"

    def __init__(self) -> None:
        self.chrome = None
        self.excel_service = ExcellWrite()
        self.screenshot_service = ScreenshotService()

    def driver_configuration(self):
        driver_configuration = Options()
        if os.name != "posix":
            driver_configuration.binary_location = WINDOWS_BASE_CHROME_INSTALLATION_PATH
        for argument in DEFAULT_CONFIG_ARGUMENTS:
            driver_configuration.add_argument(argument)
        driver_configuration.add_experimental_option("prefs", {"profile.default_content_setting_values.notifications": 2})
        driver_configuration.add_experimental_option("excludeSwitches", ["enable-automation"])
        driver_configuration.add_experimental_option("useAutomationExtension", False)
        return driver_configuration

    def prepare_chrome_driver(self):
        driver = webdriver.Chrome(options=self.driver_configuration())
        self.chrome = driver
        self.chrome.get(IKNOW_URL)
        self.chrome.maximize_window()

    def scroll_to_row(self, i: int) -> None:
        WebDriverWait(self.chrome, 10).until(EC.presence_of_element_located((By.XPATH, IKnowSearch.Constants.rowXpath(i))))
        highlight_row = self.chrome.find_element(By.XPATH, IKnowSearch.Constants.rowXpath(i))
        self.chrome.execute_script(IKnowSearch.Constants.SCROLL_SCRIPT, highlight_row)
        WebDriverWait(self.chrome, 5).until(EC.visibility_of_element_located((By.XPATH, IKnowSearch.Constants.rowXpath(i))))

    def stroke_row(self, i: int) -> None:
        highlight_row = WebDriverWait(self.chrome, 3).until(lambda d: d.find_element(By.XPATH, IKnowSearch.Constants.rowXpath(i)))
        self.chrome.execute_script(IKnowSearch.Constants.STROKE_RED.value, highlight_row)
        WebDriverWait(self.chrome, 5).until(lambda d: highlight_row.value_of_css_property("border") == "2px solid rgb(255, 0, 0)")

    def wait_rows(self) -> None:
        WebDriverWait(self.chrome, 3).until(lambda d: len(d.find_elements(By.XPATH, IKnowSearch.Constants.ROW_XPATH.value)) > 0)

    def extractRows(self) -> list:
        return self.chrome.find_elements(By.XPATH, IKnowSearch.Constants.ROW_XPATH.value)

    def wait_search_bar_and_insert(self, ip: str) -> None:
        print("enter searching ip", ip)
        search_bar = WebDriverWait(self.chrome, 10).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, IKnowSearch.Constants.SEARCH_BAR_SELECTOR.value))
        )
        self.chrome.implicitly_wait(0.5)
        search_bar.clear()
        search_bar.send_keys(ip)
        search_bar.send_keys(Keys.RETURN)
        print("entered ip", ip)

    def wait_main_content(self) -> None:
        WebDriverWait(self.chrome, 10).until(lambda d: len(d.find_elements(By.XPATH, IKnowSearch.Constants.MAIN_CONTAINER_XPATH.value)) > 0)

    def find_movie_title(self, movie_name_query) -> Output:
        time.sleep(2)
        soup = BeautifulSoup(self.chrome.page_source, "html.parser")
        table = soup.find("table")
        rs = table.find_all("tr")
        found = False
        table_rows = []
        for ri, row in enumerate(rs[1:]):
            table_rows.append(ri)
            cells = row.find_all("td")
            texts = []
            for cell in cells:
                ct = cell.getText(strip=True)
                if ct:
                    texts.append(ct)
                elif not ct:
                    texts.append("N/A")

            title, start, end = texts[3], texts[0], texts[1]
            if movie_name_query in title:
                found = True
                print(f"MATCH in title {ri}", title, movie_name_query)
                return self.Output(ri, title, start, end, False, None)
        if not found:
            return self.Output(error="Error Output")
        return self.Output(error="Error Output")

    @performance_timer()
    def search(self, ip, movie_name_query, image_save_path, bbox: tuple[int, int, int, int] | None = None) -> Output | None:
        assert ip != ""
        assert movie_name_query != ""
        assert image_save_path != ""
        try:
            time.sleep(2)
            self.wait_search_bar_and_insert(ip)
            web_table = WebDriverWait(self.chrome, 5, poll_frequency=0.5).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, self.Constants.TABLE_ROWS))
            )
            output = self.find_movie_title(movie_name_query)
            if output and output.index is not None:
                web_row = web_table[output.index]
                self.chrome.execute_script("arguments[0].scrollIntoView();", web_row)
                self.chrome.execute_script("arguments[0].style.outline = '2px solid red';", web_row)
                time.sleep(0.7)
                image_path = Path(image_save_path)
                success = self.screenshot_service.save_screenshot(image_path, bbox=bbox)
                output.tookScreenshot = success
            else:
                raise IknowMovieNotFoundException()
            return output
        except Exception as e:
            return self.Output(error=f"{e}")

    def start(
        self,
        read_iknow_path,
        output_save_path,
        output_save_name,
        movie_name_query,
        start_date_column,
        end_date_column,
        h_delta=9,
        bbox: tuple[int, int, int, int] | None = None,
    ):
        time.sleep(30)
        if not self.chrome:
            self.prepare_chrome_driver()
        ips = self.excel_service.read_ips_from_excel(read_iknow_path)

        """ Generate directory """
        output_save_url = os.path.join(output_save_path, output_save_name)
        screenshot_savepath = os.path.join(output_save_url, "screenshots")
        os.makedirs(screenshot_savepath, exist_ok=True)

        with self.excel_service.create_excel_writer(read_iknow_path, output_save_url, output_save_name) as excel_writer:
            invalid_ips = ["중복", "", None]
            valid_ips = [(ip, row) for ip, row in ips if ip not in invalid_ips]
            for ip, row in valid_ips:
                screenshot_save_url = os.path.join(screenshot_savepath, f"{row}.png")
                output = self.search(ip, movie_name_query, screenshot_save_url, bbox=bbox)

                if output is None or output.error or output.start_date is None or output.end_date is None:
                    print(f"Error processing IP {ip}: {output.error[:40] if output else 'Unknown error'}")
                    continue

                """ I/O """

                try:
                    excel_writer.iknow_write_dates(
                        row=row,
                        start_date_str=output.start_date,
                        end_date_str=output.end_date,
                        start_date_column=start_date_column,
                        end_date_column=end_date_column,
                        h_delta=h_delta,
                    )
                except Exception as e:
                    print(f"Excell write exception: {e}")
        self.chrome.quit()
