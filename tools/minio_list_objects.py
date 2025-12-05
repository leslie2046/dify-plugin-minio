from collections.abc import Generator
from typing import Any

from minio import Minio
from minio.error import S3Error
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class MinioListObjectsTool(Tool):
    """
    MinIO对象列表工具，用于列出存储桶中的对象
    """
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        bucket_name = tool_parameters.get("bucket_name")
        prefix = tool_parameters.get("prefix") or None
        recursive = tool_parameters.get("recursive", False)
        max_results = tool_parameters.get("max_results", 100)
        include_metadata = tool_parameters.get("include_metadata", False)
        
        if not bucket_name:
            yield self.create_json_message({"message": "Bucket name is required"})
            return
        
        # Get credentials from provider runtime
        access_key = self.runtime.credentials.get("access_key")
        secret_key = self.runtime.credentials.get("secret_key")
        endpoint = self.runtime.credentials.get("endpoint")
        
        try:
            # Initialize MinIO client
            client = Minio(
                endpoint.replace("http://", "").replace("https://", ""),
                access_key=access_key,
                secret_key=secret_key,
                secure=endpoint.startswith("https://")
            )
            
            # Check if bucket exists
            if not client.bucket_exists(bucket_name):
                yield self.create_json_message({
                    "message": f"Bucket '{bucket_name}' does not exist"
                })
                return
            
            # List objects
            objects = client.list_objects(
                bucket_name,
                prefix=prefix,
                recursive=recursive
            )
            
            # Collect object information
            object_list = []
            count = 0
            for obj in objects:
                if count >= max_results:
                    break
                
                # 将Object对象转换为字典
                object_info = {
                    "bucket_name": obj.bucket_name,
                    "object_name": obj.object_name,
                    "is_dir": obj.is_dir,
                }
                
                # Only include these fields for files (not directories)
                if not obj.is_dir:
                    object_info.update({
                        "size": obj.size,
                        "etag": obj.etag,
                        "last_modified": obj.last_modified.isoformat() if obj.last_modified else None,
                    })
                    
                    # 如果需要获取完整元数据，使用stat_object
                    if include_metadata:
                        try:
                            stat = client.stat_object(bucket_name, obj.object_name)
                            object_info["content_type"] = stat.content_type
                            object_info["metadata"] = dict(stat.metadata) if stat.metadata else {}
                        except Exception:
                            object_info["content_type"] = None
                            object_info["metadata"] = {}
                    else:
                        object_info["content_type"] = obj.content_type
                        object_info["metadata"] = obj.metadata if obj.metadata else {}
                
                object_list.append(object_info)
                count += 1
            
            # 输出每个对象信息
            for obj_info in object_list:
                yield self.create_json_message(obj_info)
            
            # Create summary message
            summary = f"Found {len(object_list)} object(s) in bucket '{bucket_name}'"
            if prefix:
                summary += f" with prefix '{prefix}'"
            if len(object_list) >= max_results:
                summary += f" (limited to {max_results} results)"
            yield self.create_text_message(summary)
            
        except S3Error as e:
            yield self.create_json_message({
                "message": f"MinIO S3 Error: {str(e)}"
            })
        except Exception as e:
            yield self.create_json_message({
                "message": f"Failed to list objects: {str(e)}"
            })
