from collections.abc import Generator
from typing import Any

from minio import Minio
from minio.error import S3Error
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class MinioReaderTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        object_name = tool_parameters.get("object_name")
        access_key = self.runtime.credentials.get("access_key")
        secret_key = self.runtime.credentials.get("secret_key")
        endpoint = self.runtime.credentials.get("endpoint")
        bucket_name = tool_parameters.get("bucket_name")
        client = Minio(
            endpoint.replace("http://", "").replace("https://", ""),
            access_key=access_key,
            secret_key=secret_key,
            secure=endpoint.startswith("https://")
        )
        try:
            response = client.get_object(bucket_name, object_name)
            mime_type = response.headers.get('Content-Type', 'application/octet-stream')
            content_bytes = response.read()
            response.close()
            response.release_conn()
            try:
                content_str = content_bytes.decode('utf-8')
                result_type = 'text'
                yield self.create_json_message({
                    "content": content_str,
                    "type": result_type,
                    "mime_type": mime_type,
                    "filename": object_name
                })
                yield self.create_text_message(f"Text content read from {bucket_name}/{object_name} successfully")
            except UnicodeDecodeError:
                yield self.create_text_message(f"Binary read from {bucket_name}/{object_name}.")
            yield self.create_blob_message(
                blob=content_bytes,
                meta={
                    "filename": object_name,
                    "mime_type": mime_type
                }
            )
        except S3Error as e:
            raise Exception(f"Failed to read from MinIO: {str(e)}")
        except Exception as e:
            raise Exception(f"An error occurred: {str(e)}")