# MinIO Plugin for Dify

**Author:** [leslie2046](https://github.com/leslie2046/dify-plugin-minio)  
**Version:** 0.0.6  
**Type:** tool

## Description

This plugin provides comprehensive MinIO object storage integration for Dify, including tools for reading, writing, uploading files, and listing objects with custom metadata support.

## Features

- ✅ **读取对象** - 从 MinIO 读取文件内容
- ✅ **上传内容** - 支持文本和文件上传
- ✅ **自定义元数据** - 支持为对象设置 user_metadata
- ✅ **列出对象** - 列出存储桶中的对象，支持前缀过滤和元数据获取
- ✅ **自动创建存储桶** - 上传时自动创建不存在的存储桶

---

## Tools

### 1. MinIO Reader

从 MinIO 对象存储读取数据。

**Features:**
- 读取 MinIO 存储桶中的对象
- 返回对象内容和 MIME 类型

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| bucket_name | string | Yes | 存储桶名称 |
| object_name | string | Yes | 要读取的对象名称 |

---

### 2. MinIO Uploader ⭐ **推荐**

**统一的上传工具** - 支持文本内容和文件上传，支持自定义元数据。

**Features:**
- 支持上传文本内容或文件
- **file 优先**：当同时提供 file 和 content 时，优先使用 file
- 支持 MIME 类型（文件上传时）
- 支持自定义元数据（metadata）
- 文件上传时可自动使用原始文件名

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| bucket_name | string | Yes | 存储桶名称 |
| object_name | string | No* | 对象名称（*文件上传时可选，默认使用原文件名） |
| content | string | No** | 要上传的文本内容 |
| file | file | No** | 要上传的文件（优先级高于 content） |
| metadata | string | No | JSON 格式的自定义元数据，如 `{"author": "张三", "version": "1.0"}` |

> **注意：** 
> - `content` 和 `file` 参数必须提供至少一个，不能都为空
> - 如果同时提供两者，**file 优先**（content 将被忽略）
> - metadata 会以 `x-amz-meta-` 前缀存储

**使用场景：**
- ✅ 需要灵活上传文本或文件
- ✅ 需要设置自定义元数据
- ✅ 新项目推荐使用此工具

---

### 3. MinIO Writer

专门用于写入文本内容的工具，支持自定义元数据。

**Features:**
- 将生成的文本内容写入 MinIO
- 支持自定义元数据

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| bucket_name | string | Yes | 存储桶名称 |
| content | string | Yes | 要写入的文本内容 |
| object_name | string | Yes | 对象名称 |
| metadata | string | No | JSON 格式的自定义元数据 |

---

### 4. MinIO File Uploader

专门用于文件上传的工具，支持自定义元数据。

**Features:**
- 上传文件到 MinIO
- 支持 MIME 类型
- 支持自定义元数据
- 可自动使用原始文件名

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| bucket_name | string | Yes | 存储桶名称 |
| file | file | Yes | 要上传的文件 |
| object_name | string | No | 对象名称（可选，默认使用原始文件名） |
| metadata | string | No | JSON 格式的自定义元数据 |

---

### 5. MinIO List Objects 🆕

列出 MinIO 存储桶中的对象，支持前缀过滤、递归查找和元数据获取。

**Features:**
- 列出存储桶中的所有对象
- 支持按前缀过滤
- 支持递归/非递归列表
- 可选择获取完整元数据

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| bucket_name | string | Yes | - | 存储桶名称 |
| prefix | string | No | null | 前缀过滤，如 `documents/` |
| recursive | boolean | No | false | 是否递归列出子目录 |
| max_results | number | No | 100 | 最大返回结果数 |
| include_metadata | boolean | No | false | 是否获取完整元数据（较慢） |

**返回字段：**

| Field | Type | Description |
|-------|------|-------------|
| bucket_name | string | 存储桶名称 |
| object_name | string | 对象名称 |
| is_dir | boolean | 是否为目录 |
| size | int | 对象大小（仅文件） |
| etag | string | ETag 值（仅文件） |
| last_modified | datetime | 最后修改时间（仅文件） |
| content_type | string | Content-Type（需 include_metadata=true） |
| metadata | dict | 用户元数据（需 include_metadata=true） |

**示例返回：**
```json
{
  "bucket_name": "my-bucket",
  "object_name": "documents/report.pdf",
  "is_dir": false,
  "size": 102400,
  "etag": "abc123...",
  "last_modified": "2025-12-05T10:00:00+00:00",
  "content_type": "application/pdf",
  "metadata": {"author": "张三", "version": "1.0"}
}
```

---

## Configuration

所有工具共享相同的凭证配置：

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| access_key | string | Yes | MinIO 访问密钥 ID |
| secret_key | string | Yes | MinIO 访问密钥 |
| endpoint | string | Yes | MinIO 端点 URL（如 `http://localhost:9000`） |

---

## Metadata 使用说明

### 上传时设置元数据

在上传工具中，通过 `metadata` 参数传入 JSON 格式的键值对：

```json
{
  "author": "张三",
  "department": "研发部",
  "version": "1.0"
}
```

这些元数据会自动添加 `x-amz-meta-` 前缀存储到 MinIO/S3。

### 读取元数据

使用 `MinIO List Objects` 工具，设置 `include_metadata=true` 可以获取对象的完整元数据。

---

## Security Considerations

- 确保你有权访问目标 MinIO 服务器
- 敏感信息（如密钥）应妥善保管
- 遵循最小权限原则，仅授予必要的访问权限