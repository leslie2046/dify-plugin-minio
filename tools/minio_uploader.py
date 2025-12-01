from collections.abc import Generator
from typing import Any

import io
from minio import Minio
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class MinioUploaderTool(Tool):
    """
    统一的MinIO上传工具，支持文本内容和文件上传
    """
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        bucket_name = tool_parameters.get("bucket_name")
        object_name = tool_parameters.get("object_name")
        content = tool_parameters.get("content")
        file_param = tool_parameters.get("file")
        if not file_param and not content:
            yield self.create_json_message({
                "message": "Either 'file' or 'content' parameter is required. Both cannot be empty."
            })
            return
        if file_param and content:
            content = None
        if not object_name:
            if file_param and hasattr(file_param, 'filename'):
                object_name = file_param.filename
            else:
                yield self.create_json_message({
                    "message": "Object name is required"
                })
                return
        access_key = self.runtime.credentials.get("access_key")
        secret_key = self.runtime.credentials.get("secret_key")
        endpoint = self.runtime.credentials.get("endpoint")
        
        try:
            minio_client = Minio(
                endpoint.replace("http://", "").replace("https://", ""),
                access_key=access_key,
                secret_key=secret_key,
                secure=endpoint.startswith("https://")
            )
            if not minio_client.bucket_exists(bucket_name):
                minio_client.make_bucket(bucket_name)
            if content:
                content_bytes = content.encode("utf-8")
                data_stream = io.BytesIO(content_bytes)
                data_length = len(content_bytes)
                content_type = None
                upload_type = "content"
                
            else:
                file_blob = file_param.blob if hasattr(file_param, 'blob') else file_param
                data_stream = io.BytesIO(file_blob)
                data_length = len(file_blob)
                content_type = file_param.mime_type if hasattr(file_param, 'mime_type') else None
                upload_type = "file"
            minio_client.put_object(
                bucket_name,
                object_name,
                data=data_stream,
                length=data_length,
                content_type=content_type
            )
            if upload_type == "content":
                yield self.create_text_message(
                    f"Content successfully uploaded to {bucket_name}/{object_name}"
                )
            else:
                yield self.create_text_message(
                    f"File successfully uploaded to {bucket_name}/{object_name}"
                )
            
        except Exception as e:
            yield self.create_json_message({
                "message": f"Upload failed: {str(e)}"
            })
            return
