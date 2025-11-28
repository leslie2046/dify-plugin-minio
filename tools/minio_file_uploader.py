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
                object_name = file_param.get("name") or file_param.get("url", "").split("/")[-1] or "uploaded_file"
            else:
                object_name = "uploaded_file"
        
        # 从运行时凭据中获取MinIO配置
        access_key = tool_parameters.get("access_key")
        secret_key = tool_parameters.get("secret_key")
        endpoint = tool_parameters.get("endpoint")
        bucket_name = tool_parameters.get("bucket_name")

        try:
            # 初始化MinIO客户端
            minio_client = Minio(
                endpoint.replace("http://", "").replace("https://", ""),
                access_key=access_key,
                secret_key=secret_key,
                secure=endpoint.startswith("https://")
            )

            # 确保存储桶存在
            if not minio_client.bucket_exists(bucket_name):
                minio_client.make_bucket(bucket_name)

            # 获取文件内容
            # Dify 的文件参数包含 transfer_method, url, type 等信息
            if isinstance(file_param, dict):
                transfer_method = file_param.get("transfer_method")
                
                if transfer_method == "local_file":
                    # 本地文件路径
                    file_path = file_param.get("url")
                    if file_path and os.path.exists(file_path):
                        file_size = os.path.getsize(file_path)
                        file_type = file_param.get("type", "application/octet-stream")
                        
                        with open(file_path, "rb") as file_data:
                            minio_client.put_object(
                                bucket_name,
                                object_name,
                                file_data,
                                length=file_size,
                                content_type=file_type
                            )
                    else:
                        yield self.create_json_message({"message": "File not found"})
                        return
                        
                elif transfer_method == "remote_url":
                    # 远程URL文件
                    import requests
                    file_url = file_param.get("url")
                    file_type = file_param.get("type", "application/octet-stream")
                    
                    response = requests.get(file_url, stream=True)
                    response.raise_for_status()
                    
                    file_content = response.content
                    file_stream = io.BytesIO(file_content)
                    
                    minio_client.put_object(
                        bucket_name,
                        object_name,
                        file_stream,
                        length=len(file_content),
                        content_type=file_type
                    )
                else:
                    yield self.create_json_message({"message": f"Unsupported transfer method: {transfer_method}"})
                    return
            else:
                # 如果是直接的文件流
                file_content = file_param if isinstance(file_param, bytes) else str(file_param).encode("utf-8")
                file_stream = io.BytesIO(file_content)
                
                minio_client.put_object(
                    bucket_name,
                    object_name,
                    file_stream,
                    length=len(file_content),
                    content_type="application/octet-stream"
                )

            # 返回成功消息
            yield self.create_text_message(f"File successfully uploaded to {bucket_name}/{object_name}")
            
        except Exception as e:
            yield self.create_json_message({"message": f"Upload Failed: {str(e)}"})
            return
