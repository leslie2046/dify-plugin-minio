# Minio Plugin

**Author:** [leslie2046](https://github.com/leslie2046/dify-plugin-minio)
**Version:** 0.0.3
**Type:** tool

## Description

This plugin provides comprehensive MinIO object storage integration for Dify, including tools for reading, writing text content, and uploading files.

## Tools

### 1. MinIO Reader

Read data from MinIO object storage.

**Features:**
- Read objects from MinIO buckets
- Returns object content as text

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| bucket_name | string | Yes | Bucket name in MinIO |
| object_name | string | Yes | Object name to read from MinIO |

---

### 2. MinIO Uploader ⭐ **推荐**

**统一的上传工具** - 支持文本内容和文件上传。

**Features:**
- 支持上传文本内容或文件
- **file 优先**：当同时提供 file 和 content 时，优先使用 file
- 支持 MIME 类型（文件上传时）
- 文件上传时可自动使用原始文件名

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| bucket_name | string | Yes | Bucket name in MinIO |
| object_name | string | No* | Object name in MinIO (*文件上传时可选) |
| content | string | No** | Text content to upload |
| file | file | No** | File to upload (优先级高于 content) |

> **注意：** 
> - `content` 和 `file` 参数必须提供至少一个，不能都为空
> - 如果同时提供两者，**file 优先**（content 将被忽略）

**使用场景：**
- ✅ 需要灵活上传文本或文件
- ✅ 想用一个工具处理所有上传需求
- ✅ 新项目推荐使用此工具

---

### 3. MinIO Writer

专门用于写入文本内容的工具。

**Features:**
- 将生成的文本内容写入 MinIO
- 简单直接的文本写入接口

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| bucket_name | string | Yes | Bucket name in MinIO |
| content | string | Yes | Text content to write |
| object_name | string | Yes | Object name in MinIO |

**使用场景：**
- ✅ 仅需要文本内容写入
- ✅ 习惯使用专用工具

---

### 4. MinIO File Uploader

专门用于文件上传的工具。

**Features:**
- 上传文件到 MinIO
- 支持 MIME 类型
- 可自动使用原始文件名

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| bucket_name | string | Yes | Bucket name in MinIO |
| file | file | Yes | File to upload |
| object_name | string | No | Object name (可选，默认使用原始文件名) |

**使用场景：**
- ✅ 仅需要文件上传
- ✅ 习惯使用专用工具

---

## Configuration

所有工具共享相同的凭证配置：

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| access_key | string | Yes | MinIO access key |
| secret_key | string | Yes | MinIO secret key |
| endpoint | string | Yes | MinIO endpoint URL (e.g., http://localhost:9000) |

## Security Considerations

- Ensure you have permission to access the target server
- Sensitive information such as private keys and passwords should be kept secure
- Follow the principle of least privilege, granting only necessary execution permissions

## License

[MIT](./LICENSE)



