"""
Copyright (c) 2026 Jeremy Park (Jaemin Park) <https://github.com/yjjem>

Created Date: Thursday, January 29th 2026, 11:05:23 pm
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
from datetime import datetime as dt
from google.cloud import documentai, storage
from google.cloud.storage import transfer_manager
from client.domain.detected_row import DetectedRow
from client.domain.document_with_uri import DocumentWithUri
from client.domain.parsed_document import ParsedDocument
from client.domain.rect import Rect
from client.torrent_config_controller import AppConfiguration
from service.providers.oauth_provider import google_oauth_challange_web
from utility.elapsed_time import performance_timer


class GoogleCloudService:
    def __init__(self, configuraiton: AppConfiguration) -> None:
        self.configuration = configuraiton

    @property
    def date_rect(self) -> Rect:
        return Rect.from_config_string(self.configuration.date_rect)

    @property
    def table_rect(self) -> Rect:
        return Rect.from_config_string(self.configuration.table_rect)

    @performance_timer()
    def oauth(self) -> str:
        credentials = google_oauth_challange_web()
        return credentials

    @performance_timer()
    def clear_all(self, prefix: str | None = None) -> bool:
        try:
            storage_client = storage.Client(project=self.configuration.project_id, credentials=self.oauth())
            bucket = storage_client.bucket(self.configuration.bucket_name)
            if prefix:
                blobs = bucket.list_blobs(prefix=prefix)
            else:
                blobs = bucket.list_blobs()

            if not blobs:
                print("Bucket is already empty.")
                return True
            deleted_count = 0
            for blob in blobs:
                blob.delete()
                deleted_count += 1

            print(
                f"Deleted {deleted_count} blob(s) from bucket '{self.configuration.bucket_name}'"
                + (f" with prefix '{prefix}'" if prefix else "")
            )
            return True
        except Exception as e:
            print(f"Failed to clear bucket contents: {e}")
            return False

    @performance_timer()
    def upload_contents_batched(self, upload_path, bucket_name, project_id) -> bool:
        storage_client = storage.Client(project=project_id, credentials=self.oauth())
        bucket = storage_client.bucket(bucket_name)
        step = self.configuration.file_step
        files = [
            f
            for i, f in enumerate(os.listdir(upload_path))
            if (f.endswith(".jpg") or f.endswith(".jpeg") or f.endswith(".png")) and i % int(step) == 0
        ]
        result = transfer_manager.upload_many_from_filenames(
            bucket=bucket,
            filenames=files,
            source_directory=upload_path,
            blob_name_prefix="input/object-",
        )
        isSuccess = not all(result)
        if isSuccess:
            print("Upload success")
        else:
            print("Upload failure")
        return isSuccess

    @performance_timer()
    async def process_contents_batched(self) -> bool:
        input_prefix = f"gs://{self.configuration.bucket_name}/input/"
        output_uri = f"gs://{self.configuration.bucket_name}/output/"
        async_client = documentai.DocumentProcessorServiceAsyncClient(credentials=self.oauth())
        processor_name = async_client.processor_path(
            self.configuration.project_id,
            self.configuration.location,
            self.configuration.processor_id,
        )
        request = documentai.BatchProcessRequest(
            name=processor_name,
            input_documents=documentai.BatchDocumentsInputConfig(
                gcs_prefix=documentai.GcsPrefix(gcs_uri_prefix=input_prefix),
            ),
            document_output_config=documentai.DocumentOutputConfig(
                gcs_output_config=documentai.DocumentOutputConfig.GcsOutputConfig(
                    gcs_uri=output_uri,
                    field_mask="text,pages.tokens",
                )
            ),
        )
        operation = await async_client.batch_process_documents(request=request)
        print("Waiting for operation to complete...")
        try:
            await operation.result()
            print("Batch processing Done")
            return True
        except Exception as e:
            print(f"Batch processing failed: {e}")
            return False

    @performance_timer()
    def download_results(self) -> list[DocumentWithUri]:
        try:
            project_id = self.configuration.project_id
            storage_client = storage.Client(project=project_id, credentials=self.oauth())
            bucket = storage_client.bucket(self.configuration.bucket_name)

            # List all blobs in the output prefix
            output_prefix = "output/"
            blobs = bucket.list_blobs(prefix=output_prefix)

            documents: list[DocumentWithUri] = []
            for blob in blobs:
                if not blob.name.endswith(".json"):
                    continue
                try:
                    json_content = blob.download_as_bytes()
                    document = documentai.Document.from_json(json_content, ignore_unknown_fields=True)
                    blob_path = blob.name
                    # Remove 'output/' prefix and '.json' suffix
                    if blob_path.startswith("output/object-"):
                        input_path = blob_path[7:]  # Remove "output/"
                    else:
                        input_path = blob_path
                    if input_path.endswith(".json"):
                        input_path = input_path[:-5]  # Remove ".json"
                    # Construct full GCS URI
                    gcs_uri = f"gs://{self.configuration.bucket_name}/{input_path}"
                    documents.append(DocumentWithUri(document=document, uri=gcs_uri))
                except Exception as e:
                    print(f"Failed to parse document from {blob.name}: {e}")
                    continue
            print(f"Downloaded and parsed {len(documents)} document(s) from output bucket")
            return documents
        except Exception as e:
            print(f"Failed to download results: {e}")
            return []

    def kstToNumericDate(
        self,
        dates_input: list[str],
        date_input_format: str = "%Y 년 %m 월 %d 일 %H:%M:%S",
        date_output_format: str = "%Y. %m. %d. %H:%M:%S",
    ) -> str:
        weeks = ["월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일"]
        dates = [t for t in dates_input if t not in weeks]
        kst = dt.strptime(" ".join(dates), date_input_format)
        return dt.strftime(kst, date_output_format)

    @performance_timer()
    def parse_documents(self, documents: list[DocumentWithUri]) -> list[ParsedDocument]:
        parsed_documents = []
        for doc_with_uri in documents:
            time = []
            rows: list[DetectedRow] = self.row_rects_for(self.table_rect)
            image_name = os.path.basename(doc_with_uri.uri)
            suffix_to_remove = image_name.rsplit("-")[-1]
            original_image_name = image_name.removesuffix("-" + suffix_to_remove)
            full_original_image_url = original_image_name.removeprefix("object-")
            for page in doc_with_uri.document.pages:
                for token in page.tokens:
                    vertices = token.layout.bounding_poly.vertices
                    p0, p1 = vertices[0], vertices[2]
                    box_range = range(p0.x, p1.x)
                    table_width = self.table_rect.x + self.table_rect.w
                    ip_ident_x = int(table_width * 0.0363)
                    percent_ident_x = int(table_width * 0.467)
                    token_start = token.layout.text_anchor.text_segments[0].start_index
                    token_end = token.layout.text_anchor.text_segments[0].end_index
                    text = doc_with_uri.document.text[token_start:token_end].strip()
                    bbox = Rect.from_bbox((p0.x, p0.y, p1.x, p1.y))

                    if self.date_rect.includes(bbox):
                        time.append(text.strip())

                    if bbox.y < self.table_rect.y:
                        continue

                    for row in rows:
                        if not row.rect.containsY(bbox.y + bbox.midY):
                            continue
                        if ip_ident_x in box_range:
                            row.ip = text
                        elif percent_ident_x in box_range:
                            row.percent = text
                        row.file_name = full_original_image_url
            try:
                date = self.kstToNumericDate(time)
            except Exception as e:
                print("invalid date: ", time)
                raise e
            valid_rows = [r for r in rows if r.is_valid()]
            if not valid_rows:
                continue
            parsed_documents.append(
                ParsedDocument(
                    date=date,
                    origin_image_url=full_original_image_url,
                    detected_rows=valid_rows,
                )
            )
        return parsed_documents

    def row_rects_for(self, table_rect: Rect) -> list[DetectedRow]:
        row_height = 19
        row_nums = int(table_rect.h / row_height)
        rows = [
            DetectedRow(
                row=i,
                rect=Rect(
                    table_rect.x,
                    table_rect.y + row_height * i,
                    table_rect.w,
                    row_height,
                ),
            )
            for i in range(0, row_nums)
        ]
        return rows
