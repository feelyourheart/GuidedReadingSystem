# Python后端服务启动指南

## 前置要求

确保已安装Python 3.8或更高版本。

## 启动步骤

### 1. 进入后端目录

```bash
cd /home/z/my-project/mini-services/pdf-backend
```

### 2. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 3. 使用Bun启动服务（推荐）

```bash
cd /home/z/my-project
bun run dev
```

Bun会自动检测并启动所有mini-services，包括Python后端服务。

### 4. 或手动启动Python服务

```bash
cd /home/z/my-project/mini-services/pdf-backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 3030 --reload
```

服务启动后：
- API地址: http://localhost:3030
- Swagger文档: http://localhost:3030/docs
- ReDoc: http://localhost:3030/redoc

## 测试API

### 1. 上传PDF文件

使用curl测试上传功能：

```bash
curl -X POST "http://localhost:3030/api/books/upload" \
  -F "file=@/path/to/your/book.pdf" \
  -F "title=测试书籍" \
  -F "author=测试作者"
```

### 2. 获取书籍列表

```bash
curl "http://localhost:3030/api/books"
```

### 3. 获取书籍详情

```bash
curl "http://localhost:3030/api/books/{book_id}"
```

### 4. 获取书籍章节

```bash
curl "http://localhost:3030/api/chapters/book/{book_id}"
```

## 数据库

### 数据库位置
- 文件路径: `mini-services/pdf-backend/db/reading_assistant.db`

### 重置数据库
```bash
cd /home/z/my-project/mini-services/pdf-backend
python app/db_utils.py
```

## 日志查看

### 查看Python服务日志
服务启动后，日志会直接输出到控制台。

### 查看前端开发服务器日志
```bash
tail -f /home/z/my-project/dev.log
```

## 故障排查

### 端口被占用
如果3030端口被占用，可以修改端口：
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 3031
```

### 数据库锁定
- 确保只有一个服务实例在运行
- 删除 `db/reading_assistant.db` 文件后重启服务

### PDF解析失败
- 确保PDF文件是文本型，非扫描图片
- 检查文件权限
- 查看控制台日志获取详细错误

## 与前端集成

前端通过 `XTransformPort` 参数调用Python后端：

```typescript
// 示例：上传书籍
const formData = new FormData();
formData.append('file', file);
formData.append('title', '书籍标题');

const response = await fetch('/api/books/upload?XTransformPort=3030', {
  method: 'POST',
  body: formData
});

const data = await response.json();
console.log(data);
```

## 生产部署

### 使用gunicorn（生产环境）

```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:3030
```

### 使用systemd（Linux服务）

创建 `/etc/systemd/system/pdf-backend.service`:

```ini
[Unit]
Description=PDF Backend Service
After=network.target

[Service]
Type=notify
User=your-user
WorkingDirectory=/home/z/my-project/mini-services/pdf-backend
Environment="PATH=/home/z/my-project/mini-services/pdf-backend/venv/bin"
ExecStart=/home/z/my-project/mini-services/pdf-backend/venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:3030
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：
```bash
sudo systemctl enable pdf-backend
sudo systemctl start pdf-backend
sudo systemctl status pdf-backend
```

## 性能优化建议

1. **使用虚拟环境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

2. **配置工作进程数**
根据CPU核心数调整worker数量：
```bash
gunicorn app.main:app -w $(nproc) -k uvicorn.workers.UvicornWorker
```

3. **启用缓存**
对于频繁访问的数据，考虑使用Redis缓存。

4. **PDF处理优化**
- 大文件分片处理
- 异步任务队列（Celery）
- 临时文件清理策略
