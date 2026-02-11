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

import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from openpyxl import load_workbook
from utility.elapsed_time import performance_timer
from client.whois_location_config_controller import WhoisLocationConfigController
from service.whois_search import WhoisSearch
from service.adress_search import AddressSearch
from service.location_flask_web import app


class WhoisLocationController:
    def __init__(self) -> None:
        self.excell_read_path = ""
        self.to_excell_path = ""
        self.output_path = ""
        self.save_name = ""
        self.configController = WhoisLocationConfigController()
        self._flask_server = None
        self._load_configuration()

    def _load_configuration(self):
        """Load configuration values from the config controller."""
        config = self.configController.read_configuration()
        self.ip_read_column = int(config.ip_read_column)
        self.address_column = int(config.write_address_column)
        self.to_excell_ip_column = int(config.to_excell_ip_column)
        self.batch_size = int(config.batch_size)

    """ Function(s) """

    def select_excel_read_path(self, value):
        self.excell_read_path = value

    def select_output_path(self, value):
        self.output_path = value

    def select_save_name(self, value):
        self.save_name = value

    def select_to_excell_path(self, value):
        self.to_excell_path = value

    def start_button_clicked(self):
        self._load_configuration()
        self.parse_mylocation_excel_output(self.excell_read_path)
        self.run_whois_location()

    def to_excell_row_dict(self, to_excell_path: str) -> tuple:
        to_excell_wb = load_workbook(to_excell_path)
        to_excell_ws = to_excell_wb.active
        assert to_excell_ws
        to_excell_row_dict = {}
        # Convert 1-indexed Excel column to 0-indexed array index
        ip_column_index = self.to_excell_ip_column - 1
        for row in to_excell_ws.iter_rows():
            ip = row[ip_column_index].value if ip_column_index < len(row) else None
            row_idx = row[0].row
            if ip is not None:
                to_excell_row_dict[ip] = row_idx
        return (to_excell_wb, to_excell_row_dict)

    @performance_timer()
    def parse_mylocation_excel_output(self, mylocation_excel_path: str):
        to_excell_wb, row_dict = self.to_excell_row_dict(self.to_excell_path)
        to_excell_ws = to_excell_wb.active
        mylocation_wb = load_workbook(mylocation_excel_path)
        mylocation_ws = mylocation_wb.active
        assert mylocation_ws
        ip_column_index = self.ip_read_column - 1
        for row in mylocation_ws.iter_rows(min_row=2):
            if row[1].value is not None and row[2].value is not None and row[3].value is not None:
                address = str.join(" ", [row[1].value, row[2].value, row[3].value])
                ip_value = row[ip_column_index].value if ip_column_index < len(row) else None
                ip_row = row_dict.get(ip_value, None)
                print(ip_value, ip_row)
                if ip_row is not None:
                    to_excell_ws.cell(ip_row, self.address_column).value = address
        mylocation_wb.close()
        # Save Excel file in the same directory as screenshots (output_path/save_name/)
        output_dir = os.path.join(self.output_path, self.save_name)
        os.makedirs(output_dir, exist_ok=True)
        output_save_url = os.path.join(output_dir, self.save_name + ".xlsx")
        to_excell_wb.save(output_save_url)
        to_excell_wb.close()

    def _start_flask_server(self):
        """Start Flask server in a background thread."""

        def run_flask():
            from werkzeug.serving import make_server

            server = make_server("127.0.0.1", 5000, app)
            # Store server reference in the instance
            controller_instance._flask_server = server
            server.serve_forever()

        controller_instance = self
        flask_thread = threading.Thread(target=run_flask, daemon=True)
        flask_thread.start()
        # Wait a bit for Flask to start
        time.sleep(2)

    def _stop_flask_server(self):
        """Stop Flask server."""
        try:
            if self._flask_server:
                self._flask_server.shutdown()
                print("Flask server stopped")
        except Exception as e:
            print(f"Error stopping Flask server: {e}")

    @performance_timer()
    def run_whois_location(self):
        """Run whois and address searches for rows that need processing."""
        # Excel file is saved in output_path/save_name/save_name.xlsx
        output_dir = os.path.join(self.output_path, self.save_name)
        output_file_path = os.path.join(output_dir, self.save_name + ".xlsx")
        if not os.path.exists(output_file_path):
            print(f"Output file not found: {output_file_path}")
            return

        # Create screenshot directories
        screenshots_dir = os.path.join(output_dir, "screenshots")
        whois_screenshots_dir = os.path.join(screenshots_dir, "whois")
        address_screenshots_dir = os.path.join(screenshots_dir, "address")
        os.makedirs(whois_screenshots_dir, exist_ok=True)
        os.makedirs(address_screenshots_dir, exist_ok=True)

        # Load workbook from file path (not passed as object)
        wb = load_workbook(output_file_path)
        ws = wb.active

        address_search_needed = False

        try:
            # Check if we need address search (if any row has an address)
            ip_column_index = self.to_excell_ip_column - 1
            address_column_index = self.address_column - 1
            for row in ws.iter_rows(min_row=2):
                if address_column_index < len(row) and row[address_column_index].value:
                    address_search_needed = True
                    break

            # Start Flask server only if needed (shared across all workers)
            if address_search_needed:
                print("Starting Flask server for address search...")
                self._start_flask_server()

            # Collect all rows to process
            rows_to_process = []
            ip_column_index = self.to_excell_ip_column - 1
            address_column_index = self.address_column - 1
            for row in ws.iter_rows(min_row=2):
                row_idx = row[0].row
                # Get IP from configured column (0-indexed)
                ip = None
                if ip_column_index < len(row) and row[ip_column_index].value:
                    ip = str(row[ip_column_index].value).strip()

                # Get address from configured column (0-indexed)
                address = None
                if address_column_index < len(row) and row[address_column_index].value:
                    address = str(row[address_column_index].value).strip()

                if not ip or ip == "None":
                    continue

                rows_to_process.append(
                    {
                        "row_idx": row_idx,
                        "ip": ip,
                        "address": address,
                    }
                )

            print(f"Processing {len(rows_to_process)} rows in batches of {self.batch_size}")

            # Create search instance pools (one per worker) - these will be reused for all rows
            search_pools = []
            for i in range(self.batch_size):
                whois_search = WhoisSearch()
                whois_search.prepare()
                address_search = None
                if address_search_needed:
                    address_search = AddressSearch()
                    address_search.prepare()
                search_pools.append(
                    {
                        "whois_search": whois_search,
                        "address_search": address_search,
                    }
                )

            try:
                # Process rows in parallel batches, reusing search instances
                with ThreadPoolExecutor(max_workers=self.batch_size) as executor:
                    futures = []
                    for idx, row_data in enumerate(rows_to_process):
                        # Assign search instances in round-robin fashion
                        pool_idx = idx % self.batch_size
                        search_pool = search_pools[pool_idx]
                        future = executor.submit(
                            self._process_single_row,
                            row_data["row_idx"],
                            row_data["ip"],
                            row_data["address"],
                            whois_screenshots_dir,
                            address_screenshots_dir,
                            address_search_needed,
                            search_pool["whois_search"],
                            search_pool["address_search"],
                        )
                        futures.append(future)

                    # Wait for all tasks to complete
                    for future in as_completed(futures):
                        try:
                            future.result()
                        except Exception as e:
                            print(f"Error processing row: {e}")
            finally:
                # Clean up all search instances
                for pool in search_pools:
                    pool["whois_search"].close()
                    if pool["address_search"]:
                        pool["address_search"].close()

        finally:
            # Stop Flask server if it was started
            if address_search_needed:
                print("Stopping Flask server...")
                self._stop_flask_server()
            wb.close()

    def _process_single_row(
        self,
        row_idx: int,
        ip: str,
        address: str | None,
        whois_screenshots_dir: str,
        address_screenshots_dir: str,
        address_search_needed: bool,
        whois_search: WhoisSearch,
        address_search: AddressSearch | None,
    ):
        """Process a single row using shared search instances."""
        # Search instances are reused from the pool, no need to create new ones
        print(f"Processing row {row_idx}: IP={ip}, Address={address}")

        # Use temporary paths for screenshots - only save to final location if both succeed
        whois_temp_path = os.path.join(whois_screenshots_dir, f"{row_idx}-2.tmp.png")
        address_temp_path = None
        whois_final_path = os.path.join(whois_screenshots_dir, f"{row_idx}-2.png")
        address_final_path = None

        # Always search whois first to get/verify address information
        whois_success, whois_error = whois_search.search(ip, whois_temp_path, delay=2)

        if whois_success:
            print(f"Whois search successful for IP {ip} (row {row_idx})")
            # Only perform address search if whois was successful and address exists
            if address and address_search:
                address_temp_path = os.path.join(address_screenshots_dir, f"{row_idx}-1.tmp.png")
                address_final_path = os.path.join(address_screenshots_dir, f"{row_idx}-1.png")
                address_success, address_error = address_search.search(address, address_temp_path, delay=2)

                if address_success:
                    print(f"Address search successful for {address} (row {row_idx})")
                    # Both searches succeeded - move temp files to final location
                    if os.path.exists(whois_temp_path):
                        os.rename(whois_temp_path, whois_final_path)
                    if os.path.exists(address_temp_path):
                        os.rename(address_temp_path, address_final_path)
                    print(f"Saved screenshots for row {row_idx}")
                else:
                    print(f"Address search failed for {address} (row {row_idx}): {address_error}")
                    # Delete whois screenshot since address search failed
                    if os.path.exists(whois_temp_path):
                        os.remove(whois_temp_path)
                    if os.path.exists(address_temp_path):
                        os.remove(address_temp_path)
                    print(f"Deleted screenshots for row {row_idx} due to address search failure")
            else:
                # No address to search, but whois succeeded - save whois screenshot
                if os.path.exists(whois_temp_path):
                    os.rename(whois_temp_path, whois_final_path)
                    print(f"Saved whois screenshot for row {row_idx} (no address to search)")
        else:
            print(f"Whois search failed for IP {ip} (row {row_idx}): {whois_error}")
            print(f"Skipping address search for row {row_idx} due to whois failure")
            # Delete whois temp file if it exists
            if os.path.exists(whois_temp_path):
                os.remove(whois_temp_path)
