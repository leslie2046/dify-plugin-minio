from collections.abc import Generator
from typing import Any

import io
from werkzeug import Request, Response
from minio import Minio
from minio.error import S3Error
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class MinioWriterTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        object_name = tool_parameters.get("object_name")
        
        # Get credentials from provider runtime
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
            content = response.read().decode("utf-8")
            response.close()
            response.release_conn()
            yield self.create_text_message(content)
        except S3Error as e:
            raise Exception(f"Failed to read from MinIO: {str(e)}")
        except Exception as e:
            raise Exception(f"An error occurred: {str(e)}")