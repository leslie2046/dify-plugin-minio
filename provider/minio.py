from typing import Any

from minio import Minio
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError


class MinioProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            # Extract credentials
            access_key = credentials.get("access_key")
            secret_key = credentials.get("secret_key")
            endpoint = credentials.get("endpoint")
            
            # Validate required fields
            if not access_key:
                raise ToolProviderCredentialValidationError("Access Key is required")
            if not secret_key:
                raise ToolProviderCredentialValidationError("Secret Key is required")
            if not endpoint:
                raise ToolProviderCredentialValidationError("Endpoint URL is required")
            
            # Initialize MinIO client to test connection
            minio_client = Minio(
                endpoint.replace("http://", "").replace("https://", ""),
                access_key=access_key,
                secret_key=secret_key,
                secure=endpoint.startswith("https://")
            )
            
            # Test connection by listing buckets
            list(minio_client.list_buckets())
            
        except ToolProviderCredentialValidationError:
            raise
        except Exception as e:
            raise ToolProviderCredentialValidationError(f"Failed to connect to MinIO: {str(e)}")
