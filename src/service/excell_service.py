"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Monday, February 2nd 2026, 3:20:37 am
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
from pathlib import Path
from typing import Callable, Set, Tuple
from datetime import datetime, timedelta
from openpyxl import Workbook, load_workbook
from client.domain.detected_row import DetectedRow
from service.google_cloud_service import ParsedDocument
from utility.elapsed_time import performance_timer


class ExcellWrite:
    def __init__(self) -> None:
        pass

    @performance_timer()
    def write_xlsx(
        self,
        parsed_documents: list[ParsedDocument],
        output_path: str,
        filename: str,
        existing_xlsx_path: str | None = None,
        on_complete: Callable[[[DetectedRow]], None] | None = None,
    ) -> bool:
        print(f"XLSX OUTPUT PATH: {output_path}")
        try:
            existing_ips: Set[str] = set()
            if existing_xlsx_path:
                existing_ips = self.read_ips_from_xlsx_path(existing_xlsx_path)
            wb = Workbook()
            ws = wb.active
            ws.title = "IP Data"
            total_rows = 0
            filtered_rows = 0
            valid_rows = 1
            rows_written = []
            for doc in parsed_documents:
                for row in doc.detected_rows:
                    total_rows += 1
                    ip = row.ip.strip() if row.ip else ""
                    if ip and ip in existing_ips:
                        filtered_rows += 1
                        continue
                    if ip:
                        ws.append([valid_rows, doc.date, ip])
                        print(f"row idx: {valid_rows}")
                        valid_rows += 1
                        existing_ips.add(ip)
                        rows_written.append(row)

            os.makedirs(output_path, exist_ok=True)
            filepath = os.path.join(output_path, filename)
            wb.save(filepath)

            print(f"Filtered out {filtered_rows} existing IP(s)")
            print(f"Successfully wrote {total_rows - filtered_rows} rows to {filepath}")
            on_complete(rows_written)
            return True
        except Exception as e:
            print(f"Failed to write xlsx file: {e}")
            return False

    @performance_timer()
    def read_ips_from_xlsx_path(self, xlsx_path: str, ip_column: int = 3) -> Set[str]:
        existing_ips: Set[str] = set()

        try:
            path = Path(xlsx_path)
            if not path.exists():
                print(f"Path does not exist: {xlsx_path}")
                return existing_ips
            xlsx_files = list(path.glob("*.xlsx"))

            if not xlsx_files:
                print(f"No xlsx files found in {xlsx_path}")
                return existing_ips

            print(f"Reading IPs from {len(xlsx_files)} xlsx file(s) in {xlsx_path}")

            for xlsx_file in xlsx_files:
                try:
                    wb = load_workbook(xlsx_file, read_only=True)
                    for sheet_name in wb.sheetnames:
                        ws = wb[sheet_name]
                        for row in ws.iter_rows(min_row=2, values_only=False):
                            if len(row) >= ip_column:
                                ip_cell = row[ip_column - 1]
                                if ip_cell and ip_cell.value:
                                    ip = str(ip_cell.value).strip()
                                    if ip:
                                        existing_ips.add(ip)
                    wb.close()
                except Exception as e:
                    print(f"Error reading {xlsx_file}: {e}")
                    continue

            print(f"Found {len(existing_ips)} existing IP address(es)")
            return existing_ips

        except Exception as e:
            print(f"Failed to read IPs from xlsx path: {e}")
            return existing_ips

    @performance_timer()
    def filter_ips_from_existing(
        self,
        parsed_documents: list[ParsedDocument],
        existing_xlsx_path: str,
        ip_column: int = 3,
    ) -> list[ParsedDocument]:
        existing_ips = self.read_ips_from_xlsx_path(existing_xlsx_path, ip_column)

        if not existing_ips:
            return parsed_documents

        filtered_docs = []
        for doc in parsed_documents:
            filtered_rows = []
            for row in doc.detected_rows:
                ip = row.ip.strip() if row.ip else ""
                if ip and ip not in existing_ips:
                    filtered_rows.append(row)
            if filtered_rows:
                filtered_doc = ParsedDocument(
                    date=doc.date,
                    origin_image_url=doc.origin_image_url,
                    detected_rows=filtered_rows,
                )
                filtered_docs.append(filtered_doc)

        return filtered_docs

    @performance_timer()
    def read_ips_from_excel(self, excel_path: str) -> list[Tuple[str, int]]:
        ips = []
        try:
            wb = load_workbook(excel_path)
            ws = wb.active
            assert ws

            for row in ws.iter_rows():
                value = row[2].value
                rn = row[0].row
                print(value)
                if value:
                    values = (value, rn)
                    ips.append(values)
                # if value and not row[4].value:
                #     values = (value, rn)
                #     ips.append(values)
            wb.close()
        except Exception as e:
            print(f"Error reading Excel file: {e}")
        print(f"Total tuples reading from file: {len(ips)}")
        return ips

    @performance_timer()
    def create_excel_writer(self, excel_path: str, output_save_path: Path, output_save_name: str):
        """
        Create an Excel writer context that maintains workbook state across multiple writes.

        Args:
            excel_path: Path to the source Excel file
            output_save_path: Directory path where the output Excel file will be saved
            output_save_name: Name of the output Excel file (without .xlsx extension)

        Returns:
            ExcelWriterContext: Context manager for writing to Excel
        """
        return ExcelWriterContext(excel_path, output_save_path, output_save_name)


class ExcelWriterContext:
    """Context manager for writing dates to Excel file with maintained workbook state."""

    def __init__(self, excel_path: str, output_save_path: Path, output_save_name: str):
        self.excel_path = excel_path
        self.output_save_path = output_save_path
        self.output_save_name = output_save_name
        self.wb = None
        self.ws = None

    def __enter__(self):
        self.wb = load_workbook(self.excel_path)
        self.ws = self.wb.active
        assert self.ws
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.wb:
            self.wb.close()

    @performance_timer()
    def iknow_write_dates(
        self,
        row: int,
        start_date_str: str,
        end_date_str: str,
        start_date_column: int = 2,
        end_date_column: int = 3,
        h_delta: int = 9,
    ) -> bool:
        try:
            input_date_format = "%Y. %m. %d. %p %I:%M:%S"
            output_date_format = "%Y-%m-%d %H:%M:%S"
            start_date = datetime.strptime(start_date_str.replace("오후", "PM").replace("오전", "AM"), input_date_format)
            end_date = datetime.strptime(end_date_str.replace("오후", "PM").replace("오전", "AM"), input_date_format)
            start_date = datetime.strftime(start_date + timedelta(hours=h_delta), output_date_format)
            end_date = datetime.strftime(end_date + timedelta(hours=h_delta), output_date_format)

            self.ws.cell(row, start_date_column).value = start_date
            self.ws.cell(row, end_date_column).value = end_date

            wb_save_url = os.path.join(self.output_save_path, (self.output_save_name + ".xlsx"))
            print(wb_save_url)
            self.wb.save(wb_save_url)
            return True
        except Exception as e:
            print(f"Error writing dates to Excel: {e}")
            print(f"    L Error result: {start_date_str, end_date_str}")
            return False
