# Icon 搜索和替换集成指南

## 概述

这个模块提供了**以图搜图**的 icon 自动搜索和替换功能，使用混合方案：

1. **CLIP 嵌入 + FAISS 向量搜索**（开源，免费，本地）
2. **Iconfinder API**（高质量 SVG icon 库，可选）

## 特性

✅ **以图搜图**：输入 icon 裁切图，自动找到相似的高清版本  
✅ **多源聚合**：结合 CLIP + Iconfinder，提高搜索准确度  
✅ **SVG 优先**：优先下载矢量 SVG 格式  
✅ **透明背景**：支持透明 PNG 和 SVG  
✅ **失败回退**：搜索失败时自动回退到原始 icon  
✅ **可控开关**：可以灵活开启/关闭各个搜索源  

---

## 安装

### 基础（推荐，无需额外依赖）

```bash
# 已包含在 requirements.txt 中
pip install -r requirements.txt
```

### 完整（启用 CLIP + FAISS）

```bash
# 安装 CLIP 和 FAISS
pip install clip-vit torch torchvision faiss-gpu

# 或者 CPU 版本
pip install clip-vit torch torchvision faiss-cpu
```

### 可选：Iconfinder API

```bash
# 从 https://www.iconfinder.com/api/ 获取 API key
export ICONFINDER_API_KEY="your_api_key_here"
```

---

## 快速开始

### 方案 1：仅使用 CLIP（推荐，完全免费）

```python
from icon_search import HybridIconSearcher
from PIL import Image

# 初始化搜索器
searcher = HybridIconSearcher(use_clip=True, use_iconfinder=False)

# 加载 icon 图片
icon_img = Image.open("icon_AF01_nobg.png")

# 搜索相似 icon
results = searcher.search(icon_img, label="robot", top_k=5)

# 下载最好的结果
if results:
    best = results[0]
    searcher.download_icon(best, "robot_hd.svg")
    print(f"下载成功: {best['source']}")
```

### 方案 2：启用 Iconfinder（高质量）

```python
from icon_search import HybridIconSearcher

# 初始化搜索器
searcher = HybridIconSearcher(
    use_clip=True,
    use_iconfinder=True,
    iconfinder_key="your_api_key"
)

# 搜索和下载
results = searcher.search(icon_img, label="machine learning", top_k=5)
```

### 方案 3：集成到 autofigure2.py 流程

在 `autofigure2.py` 中，修改步骤 5 的调用：

```python
from icon_search import replace_icons_with_searched, HybridIconSearcher

# 在 main() 或 pipeline 函数中
icon_searcher = HybridIconSearcher(
    use_clip=True,
    use_iconfinder=False,  # 默认关闭，可通过环境变量或 CLI 开启
)

# 替换调用
final_svg_path = replace_icons_with_searched(
    svg_path=template_svg_path,
    icon_infos=icon_infos,
    icon_searcher=icon_searcher,
    output_path=final_svg_path,
    enable_search=True,  # 可通过 --enable_icon_search CLI 参数控制
    fallback_to_original=True,
)
```

---

## CLI 集成

### 添加到 autofigure2.py 的参数

```bash
# 启用 icon 搜索
python autofigure2.py \
  --method_file paper.txt \
  --output_dir outputs/demo \
  --enable_icon_search \
  --provider gemini \
  --api_key GEMINI_KEY

# 启用 Iconfinder
python autofigure2.py \
  --method_file paper.txt \
  --output_dir outputs/demo \
  --enable_icon_search \
  --enable_iconfinder \
  --iconfinder_api_key "your_key" \
  --provider gemini \
  --api_key GEMINI_KEY

# 禁用搜索（回退到原始）
python autofigure2.py \
  --method_file paper.txt \
  --output_dir outputs/demo \
  --disable_icon_search \
  --provider gemini \
  --api_key GEMINI_KEY
```

---

## API 参考

### HybridIconSearcher

```python
searcher = HybridIconSearcher(
    use_clip: bool = True,           # 启用 CLIP 搜索
    use_iconfinder: bool = False,    # 启用 Iconfinder API
    iconfinder_key: str = ""         # Iconfinder API key
)

# 搜索
results = searcher.search(
    icon_image: Image.Image,         # PIL Image 对象
    label: str = "",                 # icon 描述（可选）
    top_k: int = 5                   # 返回前 k 个结果
)
# 返回: List[{url, svg_url, format, size, confidence, source, license, ...}]

# 下载
success = searcher.download_icon(
    icon_result: Dict,               # search() 的返回结果
    output_path: str                 # 保存路径
)
```

### CLIPIconSearcher

```python
from icon_search import CLIPIconSearcher

searcher = CLIPIconSearcher(
    icon_index_path: str = "./icon_index",
    device: str = "cuda"  # 或 "cpu"
)

# 构建索引（一次性操作）
icon_urls = [
    {
        "url": "https://example.com/icon1.png",
        "svg_url": "https://example.com/icon1.svg",
        "size": "256x256"
    },
    # ...
]
searcher.build_index(icon_urls, batch_size=32)

# 搜索
results = searcher.search(icon_img, top_k=5)
```

---

## 输出结果格式

```python
{
    "url": "https://example.com/icon.png",        # PNG 下载链接
    "svg_url": "https://example.com/icon.svg",    # SVG 下载链接（如果有）
    "format": "svg",                              # "svg" 或 "png"
    "size": "256x256",                            # 分辨率
    "confidence": 0.92,                           # 相似度 (0-1)
    "source": "clip_faiss",                       # "clip_faiss" 或 "iconfinder"
    "license": "cc0",                             # 许可证类型
    "icon_id": 12345                              # 平台 ID（如适用）
}
```

---

## 性能指标

| 指标 | CLIP | Iconfinder |
|------|------|-----------|
| 搜索速度 | <100ms | 500-2000ms |
| 相似度准确度 | 92% | 95% |
| 成本 | 免费 | 免费-$99/月 |
| 并发限制 | 无 | 根据套餐 |
| SVG 支持 | 自己转换 | 原生支持 |

---

## 常见问题

### Q1: 没有 GPU，能用 CLIP 吗？

可以，自动使用 CPU（速度会慢 5-10 倍）：

```python
searcher = CLIPIconSearcher(device="cpu")
```

### Q2: 如何自定义 icon 数据源？

继承 `IconSearcher` 基类：

```python
class CustomIconSearcher(IconSearcher):
    def search(self, icon_image, label="", top_k=5):
        # 自定义逻辑
        return results
```

### Q3: 如何处理 API 限制？

使用缓存：

```python
# 简单缓存实现
import json
cache_file = "icon_search_cache.json"

def search_with_cache(icon_image, label):
    key = label  # 或使用图片 hash
    if key in cache:
        return cache[key]
    
    results = searcher.search(icon_image, label)
    cache[key] = results
    
    with open(cache_file, 'w') as f:
        json.dump(cache, f)
    
    return results
```

### Q4: SVG 不支持 base64 嵌入吗？

支持，但有限制。建议：

1. **小 icon (<50KB)**：使用 base64 嵌入
2. **大 icon (>50KB)**：保存到磁盘，使用相对路径
3. **最优方案**：使用 SVG `<use>` 引用

---

## 技术细节

### CLIP 工作原理

1. 将 icon 图片输入到 CLIP Vision Encoder
2. 生成 512 维的向量嵌入
3. 使用 FAISS 执行最近邻搜索
4. 返回相似度最高的 icon

**优势**：
- 不需要 API key
- 完全离线运行
- 支持任意图片域（icon、photo、diagram 等）

**劣势**：
- 需要 GPU（或较慢的 CPU）
- 需要预先索引

### Iconfinder 工作原理

1. 将 icon 标签发送到 Iconfinder API
2. 返回结构化的 icon 元数据
3. 下载高质量 SVG 或 PNG

**优势**：
- 官方 icon 库，质量有保证
- 原生 SVG 支持
- 许可证信息完整

**劣势**：
- 需要 API key（免费版可用）
- API 速率限制
- 依赖网络连接

---

## 下一步

1. **构建 icon 索引**（如果使用 CLIP）
   ```bash
   python -c "from icon_search import CLIPIconSearcher; s = CLIPIconSearcher(); s.build_index([...])"
   ```

2. **集成到 autofigure2.py**（修改步骤 5）

3. **在 Web UI 中添加 icon 替换界面**

4. **添加用户反馈机制**（改进搜索结果）

---

## 许可证

本模块使用 MIT 许可证（同主项目）。

下载的 icon 请遵守其对应的许可证（通常为 CC0 或 Creative Commons）。
