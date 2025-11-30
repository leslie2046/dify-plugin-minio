from collections.abc import Generator
from typing import Any

import io
import os
from minio import Minio
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class MinioFileUploaderTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        
        # 从参数中获取文件和配置信息
        file_param = tool_parameters.get("file")
        object_name = tool_parameters.get("object_name")
        
        # 验证文件参数
        if not file_param:
            yield self.create_json_message({"message": "File is required"})
            return
        
        # 文件参数是一个包含 transfer_method, url, type 等信息的对象
        # 如果没有指定 object_name，使用文件的原始名称
        if not object_name:
            # 尝试从文件参数中获取文件名
            if isinstance(file_param, dict):
                # 从 URL 或其他元数据中提取文件名
                object_name = file_param.get("filename") or file_param.get("remote_url", "").split("/")[-1] or "uploaded_file"
            else:
                object_name = "uploaded_file"
        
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
            if isinstance(file_param, dict):
                transfer_method = file_param.get("transfer_method")
                
                if transfer_method == "local_file":
                    file_path = file_param.get("url")
                    if file_path and os.path.exists(file_path):
                        file_size = os.path.getsize(file_path)
                        
                        with open(file_path, "rb") as file_data:
                            minio_client.put_object(
                                bucket_name,
                                object_name,
                                data=file_data,
                                length=file_size,
                            )
                    else:
                        yield self.create_json_message({"message": "File not found"})
                        return
                        
                elif transfer_method == "remote_url":
                    import requests
                    file_url = file_param.get("url")
                    response = requests.get(file_url, stream=True)
                    response.raise_for_status()
                    file_content = response.content
                    file_stream = io.BytesIO(file_content)
                    minio_client.put_object(
                        bucket_name,
                        object_name,
                        data=file_stream,
                        length=len(file_content),
                    )
                else:
                    yield self.create_json_message({"message": f"Unsupported transfer method: {transfer_method}"})
                    return
            else:
                file_content = file_param if isinstance(file_param, bytes) else str(file_param).encode("utf-8")
                file_stream = io.BytesIO(file_content)
                minio_client.put_object(
                    bucket_name,
                    object_name,
                    data=file_stream,
                    length=len(file_content),
                )
            yield self.create_text_message(f"File successfully uploaded to {bucket_name}/{object_name}")
        except Exception as e:
            yield self.create_json_message({"message": f"Upload Failed: {str(e)}"})
            return
