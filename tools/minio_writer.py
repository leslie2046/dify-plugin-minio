from collections.abc import Generator
from typing import Any

import io
import json
from minio import Minio
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class MinioWriterTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        content = tool_parameters.get("content")
        object_name = tool_parameters.get("object_name")
        metadata_str = tool_parameters.get("metadata")
        
        if not content or not object_name:
            yield self.create_json_message({"message": "Content and object_name are required"})
            return
        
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
            minio_client = Minio(
                endpoint.replace("http://", "").replace("https://", ""),
                access_key=access_key,
                secret_key=secret_key,
                secure=endpoint.startswith("https://")
            )
            if not minio_client.bucket_exists(bucket_name):
                minio_client.make_bucket(bucket_name)
            content_bytes = content.encode("utf-8")
            content_stream = io.BytesIO(content_bytes)
            minio_client.put_object(
                bucket_name,
                object_name,
                content_stream,
                length=len(content_bytes),
                metadata=metadata
            )
            
            success_msg = f"Content successfully written to {bucket_name}/{object_name}"
            if metadata:
                success_msg += f" with metadata: {json.dumps(metadata, ensure_ascii=False)}"
            yield self.create_text_message(success_msg)
        except Exception as e:
            yield self.create_json_message({"message": f"Write Failed: {str(e)}"})
            return