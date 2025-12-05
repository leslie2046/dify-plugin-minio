from collections.abc import Generator
from typing import Any

import io
import json
from minio import Minio
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class MinioFileUploaderTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        # Get file and configuration
        file_param = tool_parameters.get("file")
        object_name = tool_parameters.get("object_name")
        metadata_str = tool_parameters.get("metadata")
        
        # Validate file parameter
        if not file_param:
            yield self.create_json_message({"message": "File is required"})
            return
        
        # If no object_name specified, use the original filename
        if not object_name:
            object_name = file_param.filename if hasattr(file_param, 'filename') else "uploaded_file"
        
        # 解析自定义metadata
        metadata = None
        if metadata_str:
            try:
                metadata = json.loads(metadata_str)
                if not isinstance(metadata, dict):
                    yield self.create_json_message({
                        "message": "Metadata must be a valid JSON object (key-value pairs)"
                    })
                    return
            except json.JSONDecodeError as e:
                yield self.create_json_message({
                    "message": f"Invalid metadata JSON format: {str(e)}"
                })
                return
        
        # Get credentials from provider runtime
        access_key = self.runtime.credentials.get("access_key")
        secret_key = self.runtime.credentials.get("secret_key")
        endpoint = self.runtime.credentials.get("endpoint")
        bucket_name = tool_parameters.get("bucket_name")

        try:
            # Initialize MinIO client
            minio_client = Minio(
                endpoint.replace("http://", "").replace("https://", ""),
                access_key=access_key,
                secret_key=secret_key,
                secure=endpoint.startswith("https://")
            )
            
            # Ensure bucket exists
            if not minio_client.bucket_exists(bucket_name):
                minio_client.make_bucket(bucket_name)
            
            # Get file content - use blob attribute directly
            file_blob = file_param.blob if hasattr(file_param, 'blob') else file_param
            file_stream = io.BytesIO(file_blob)
            file_size = len(file_blob)
            
            # Get MIME type if available
            content_type = file_param.mime_type if hasattr(file_param, 'mime_type') else None
            
            # Upload to MinIO
            minio_client.put_object(
                bucket_name,
                object_name,
                data=file_stream,
                length=file_size,
                content_type=content_type,
                metadata=metadata
            )
            
            success_msg = f"File successfully uploaded to {bucket_name}/{object_name}"
            if metadata:
                success_msg += f" with metadata: {json.dumps(metadata, ensure_ascii=False)}"
            yield self.create_text_message(success_msg)
            
        except Exception as e:
            yield self.create_json_message({"message": f"Upload Failed: {str(e)}"})
            return
