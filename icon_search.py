"""
Icon 搜索和替换模块 - 使用以图搜图技术 (Reverse Image Search)

支持两种策略：
1. CLIP 嵌入 + FAISS 向量搜索（本地，快速，免费）
2. Iconfinder API（高质量 SVG 库，需要 API key）

流程：
1. 从裁切的 icon 图片生成 CLIP 嵌入
2. 使用 FAISS 向量搜索找到相似的高清 icon
3. 下载 SVG 格式的 icon
4. 替换 final.svg 中的低清 icon
"""

import io
import os
import json
import base64
import shutil
import time
import urllib.parse
from pathlib import Path
from typing import Optional, List, Dict, Tuple, Any
import logging

import numpy as np
import requests
from PIL import Image

# 可选依赖
try:
    import clip
    import torch
    import faiss
    HAS_CLIP = True
except ImportError:
    HAS_CLIP = False

logger = logging.getLogger(__name__)


class IconSearcher:
    """通用 icon 搜索器基类"""

    def __init__(self):
        self.name = "base"

    def search(self, icon_image: Image.Image, label: str = "", top_k: int = 5) -> List[Dict[str, Any]]:
        """
        搜索相似 icon

        Args:
            icon_image: PIL Image 对象
            label: icon 标签/描述
            top_k: 返回前 k 个结果

        Returns:
            List of dicts with keys:
                - url: icon 下载链接
                - format: 格式 ('svg', 'png')
                - size: 尺寸 (如 '256x256')
                - confidence: 相似度分数 (0-1)
                - source: 数据源
                - license: 许可证信息
        """
        raise NotImplementedError


class CLIPIconSearcher(IconSearcher):
    """基于 CLIP 嵌入的本地 icon 搜索器"""

    def __init__(self, icon_index_path: str = "./icon_index", device: Optional[str] = None):
        """
        初始化 CLIP 搜索器

        Args:
            icon_index_path: FAISS 索引目录路径
            device: 'cuda' 或 'cpu'（默认自动选择）
        """
        if not HAS_CLIP:
            raise ImportError("CLIP 模块未安装。请运行: pip install clip-vit torch faiss-gpu")

        self.name = "clip"

        # 自动选择设备
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"

        self.device = device
        self.icon_index_path = Path(icon_index_path)

        # 加载 CLIP 模型
        logger.info(f"加载 CLIP 模型到 {device}...")
        self.model, self.preprocess = clip.load("ViT-B/32", device=device)
        self.model.eval()

        # 加载 FAISS 索引
        self._load_index()

    def _load_index(self):
        """加载预先构建的 FAISS 索引"""
        index_file = self.icon_index_path / "icon_embeddings.faiss"
        metadata_file = self.icon_index_path / "icon_metadata.json"

        if not index_file.exists() or not metadata_file.exists():
            logger.warning(f"FAISS 索引不存在于 {self.icon_index_path}，请先运行 build_icon_index()")
            self.index = None
            self.metadata = []
            return

        # 加载 FAISS 索引
        self.index = faiss.read_index(str(index_file))
        logger.info(f"FAISS 索引加载成功，包含 {self.index.ntotal} 个 icon")

        # 加载元数据
        with open(metadata_file, 'r') as f:
            self.metadata = json.load(f)

    def build_index(self, icon_urls: List[Dict[str, str]], batch_size: int = 32):
        """
        构建 CLIP 嵌入索引

        Args:
            icon_urls: icon 信息列表 [{"url": "...", "svg_url": "...", "size": "256x256"}, ...]
            batch_size: 批处理大小
        """
        logger.info(f"开始构建 CLIP 索引，共 {len(icon_urls)} 个 icon...")

        os.makedirs(self.icon_index_path, exist_ok=True)

        embeddings = []
        valid_metadata = []

        for i, icon_info in enumerate(icon_urls):
            if i % batch_size == 0:
                logger.info(f"处理进度: {i}/{len(icon_urls)}")

            try:
                # 下载 icon
                response = requests.get(icon_info["url"], timeout=10)
                if response.status_code != 200:
                    continue

                # 转换为 PIL Image
                icon_img = Image.open(io.BytesIO(response.content))
                if icon_img.mode != 'RGB':
                    icon_img = icon_img.convert('RGB')

                # CLIP 预处理和编码
                with torch.no_grad():
                    image_tensor = self.preprocess(icon_img).unsqueeze(0).to(self.device)
                    embedding = self.model.encode_image(image_tensor).cpu().numpy()

                embeddings.append(embedding[0])
                valid_metadata.append(icon_info)

            except Exception as e:
                logger.warning(f"处理 icon {icon_info.get('url', 'unknown')} 失败: {e}")
                continue

        if not embeddings:
            logger.error("没有成功处理任何 icon")
            return

        # 构建 FAISS 索引
        embeddings = np.array(embeddings).astype('float32')

        # L2 归一化
        faiss.normalize_L2(embeddings)

        # 创建 FAISS 索引（使用 IndexFlatIP 处理归一化向量）
        self.index = faiss.IndexFlatIP(embeddings.shape[1])
        self.index.add(embeddings)

        # 保存索引
        index_file = self.icon_index_path / "icon_embeddings.faiss"
        faiss.write_index(self.index, str(index_file))

        # 保存元数据
        metadata_file = self.icon_index_path / "icon_metadata.json"
        with open(metadata_file, 'w') as f:
            json.dump(valid_metadata, f, indent=2)

        self.metadata = valid_metadata
        logger.info(f"索引构建完成，已保存 {len(embeddings)} 个 icon 到 {self.icon_index_path}")

    def search(self, icon_image: Image.Image, label: str = "", top_k: int = 5) -> List[Dict[str, Any]]:
        """使用 CLIP 搜索相似 icon"""
        if self.index is None or len(self.metadata) == 0:
            logger.warning("FAISS 索引未加载，返回空结果")
            return []

        try:
            # 预处理输入图像
            if icon_image.mode != 'RGB':
                icon_image = icon_image.convert('RGB')

            # CLIP 编码
            with torch.no_grad():
                image_tensor = self.preprocess(icon_image).unsqueeze(0).to(self.device)
                query_embedding = self.model.encode_image(image_tensor).cpu().numpy()

            # L2 归一化
            query_embedding = query_embedding.astype('float32')
            faiss.normalize_L2(query_embedding)

            # FAISS 搜索
            distances, indices = self.index.search(query_embedding, min(top_k, self.index.ntotal))

            # 构建结果
            results = []
            for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
                if idx == -1:  # 无效结果
                    continue

                metadata = self.metadata[idx]
                results.append({
                    "url": metadata.get("url"),
                    "svg_url": metadata.get("svg_url"),
                    "format": "svg" if metadata.get("svg_url") else "png",
                    "size": metadata.get("size", "256x256"),
                    "confidence": float(distance),  # FAISS 返回的相似度
                    "source": "clip_faiss",
                    "license": metadata.get("license", "unknown"),
                })

            logger.info(f"CLIP 搜索完成，找到 {len(results)} 个相似 icon")
            return results

        except Exception as e:
            logger.error(f"CLIP 搜索失败: {e}")
            return []


class IconfinderSearcher(IconSearcher):
    """Iconfinder API 搜索器"""

    def __init__(self, api_key: str = ""):
        """
        初始化 Iconfinder 搜索器

        Args:
            api_key: Iconfinder API key (从 https://www.iconfinder.com/api/swagger/ 获取)
        """
        self.name = "iconfinder"
        self.api_key = api_key or os.getenv("ICONFINDER_API_KEY", "")
        self.base_url = "https://www.iconfinder.com/api/v3"

        if not self.api_key:
            logger.warning("Iconfinder API key 未设置，搜索功能不可用")

    def search(self, icon_image: Image.Image, label: str = "", top_k: int = 5) -> List[Dict[str, Any]]:
        """
        使用 Iconfinder API 搜索 icon

        此方法使用文本查询（因为 Iconfinder API 不直接支持以图搜图）
        需要通过 LLM 先将 icon 图片转换为描述文本
        """
        if not self.api_key:
            logger.warning("Iconfinder API key 未设置")
            return []

        if not label:
            logger.warning("未提供 icon 描述，无法搜索")
            return []

        try:
            # 调用 Iconfinder API
            params = {
                "query": label,
                "count": top_k,
                "style": "solid",  # 倾向于实心风格的 icon
            }
            headers = {"Authorization": f"Bearer {self.api_key}"}

            response = requests.get(
                f"{self.base_url}/icons/search",
                params=params,
                headers=headers,
                timeout=10
            )

            if response.status_code != 200:
                logger.error(f"Iconfinder API 错误: {response.status_code}")
                return []

            data = response.json()
            results = []

            for icon in data.get("icons", []):
                # 优先选择 SVG 格式
                svg_url = None
                png_url = None

                for raster in icon.get("raster_sizes", []):
                    if raster.get("size") == 256 or raster.get("size") == 512:
                        png_url = raster.get("formats", [{}])[0].get("download_url")

                for vector in icon.get("vector_sizes", []):
                    svg_url = vector.get("formats", [{}])[0].get("download_url")

                if svg_url or png_url:
                    results.append({
                        "url": png_url,
                        "svg_url": svg_url,
                        "format": "svg" if svg_url else "png",
                        "size": str(icon.get("raster_sizes", [{}])[0].get("size", 256)) + "x" + str(icon.get("raster_sizes", [{}])[0].get("size", 256)),
                        "confidence": 0.8,  # Iconfinder 作为官方搜索源给高分
                        "source": "iconfinder",
                        "license": icon.get("license_type", "unknown"),
                        "icon_id": icon.get("icon_id"),
                    })

            logger.info(f"Iconfinder 搜索完成，找到 {len(results)} 个 icon")
            return results

        except Exception as e:
            logger.error(f"Iconfinder 搜索失败: {e}")
            return []


class HybridIconSearcher:
    """混合搜索器 - 结合多个搜索源"""

    def __init__(self, use_clip: bool = True, use_iconfinder: bool = False, iconfinder_key: str = ""):
        """
        初始化混合搜索器

        Args:
            use_clip: 是否使用 CLIP 搜索
            use_iconfinder: 是否使用 Iconfinder API
            iconfinder_key: Iconfinder API key
        """
        self.searchers: List[IconSearcher] = []

        if use_clip and HAS_CLIP:
            try:
                self.searchers.append(CLIPIconSearcher())
                logger.info("CLIP 搜索器已启用")
            except Exception as e:
                logger.warning(f"CLIP 搜索器初始化失败: {e}")

        if use_iconfinder:
            self.searchers.append(IconfinderSearcher(iconfinder_key))
            logger.info("Iconfinder 搜索器已启用")

        if not self.searchers:
            logger.warning("没有可用的搜索器，icon 搜索功能不可用")

    def search(self, icon_image: Image.Image, label: str = "", top_k: int = 5) -> List[Dict[str, Any]]:
        """
        使用所有可用搜索器进行搜索，合并结果

        Returns:
            按相似度排序的 icon 列表
        """
        if not self.searchers:
            logger.warning("没有可用的搜索器")
            return []

        all_results = []

        for searcher in self.searchers:
            try:
                results = searcher.search(icon_image, label, top_k)
                all_results.extend(results)
            except Exception as e:
                logger.error(f"{searcher.name} 搜索失败: {e}")
                continue

        # 按相似度排序并去重
        seen_urls = set()
        unique_results = []

        for result in sorted(all_results, key=lambda x: x.get("confidence", 0), reverse=True):
            url = result.get("svg_url") or result.get("url")
            if url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(result)

        return unique_results[:top_k]

    def download_icon(self, icon_result: Dict[str, Any], output_path: str) -> bool:
        """
        下载 icon（优先 SVG）

        Args:
            icon_result: 搜索结果
            output_path: 保存路径

        Returns:
            是否下载成功
        """
        # 优先选择 SVG
        url = icon_result.get("svg_url") or icon_result.get("url")

        if not url:
            logger.error("没有可用的下载链接")
            return False

        try:
            response = requests.get(url, timeout=15)
            if response.status_code == 200:
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                logger.info(f"Icon 下载成功: {output_path}")
                return True
            else:
                logger.error(f"下载失败，状态码: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Icon 下载失败: {e}")
            return False


def replace_icons_with_searched(
    svg_path: str,
    icon_infos: List[Dict[str, Any]],
    icon_searcher: HybridIconSearcher,
    output_path: str,
    enable_search: bool = True,
    fallback_to_original: bool = True,
) -> str:
    """
    高级 icon 替换函数 - 先搜索高清版本再填充

    Args:
        svg_path: SVG 模板路径
        icon_infos: 原始 icon 信息列表
        icon_searcher: icon 搜索器实例
        output_path: 输出 SVG 路径
        enable_search: 是否启用网络搜索
        fallback_to_original: 搜索失败时是否回退到原始 icon

    Returns:
        输出 SVG 路径
    """
    logger.info("=" * 60)
    logger.info("步骤 5.5：高清 Icon 搜索和替换")
    logger.info("=" * 60)

    if not enable_search:
        logger.info("Icon 搜索已禁用，跳过此步骤")
        # 使用原始流程
        try:
            from autofigure2 import replace_icons_in_svg
            return replace_icons_in_svg(svg_path, icon_infos, output_path)
        except ImportError:
            logger.error("无法导入 replace_icons_in_svg，复制原始 SVG 到输出路径")
            shutil.copy(svg_path, output_path)
            return output_path

    with open(svg_path, 'r', encoding='utf-8') as f:
        svg_content = f.read()

    replaced_count = 0

    for icon_info in icon_infos:
        label = icon_info.get("label", "")
        label_clean = label.replace("<", "").replace(">", "")
        nobg_path = icon_info.get("nobg_path")

        if not nobg_path or not Path(nobg_path).exists():
            logger.warning(f"Icon 文件不存在: {nobg_path}")
            continue

        try:
            # 加载原始 icon 图片
            original_icon = Image.open(nobg_path)

            # 搜索相似的高清 icon
            logger.info(f"搜索 icon {label}...")
            search_results = icon_searcher.search(original_icon, label=label_clean, top_k=3)

            if not search_results:
                logger.warning(f"未找到 icon {label} 的搜索结果，使用原始 icon")
                if fallback_to_original:
                    # 读取原始 icon 并转换为 base64
                    with open(nobg_path, 'rb') as f:
                        icon_b64 = base64.b64encode(f.read()).decode("utf-8")
                    # 替换 SVG 中的占位符
                    placeholder = f'id="icon_{label_clean}"'
                    if placeholder in svg_content:
                        svg_content = svg_content.replace(
                            f'<image id="icon_{label_clean}"',
                            f'<image id="icon_{label_clean}" xlink:href="data:image/png;base64,{icon_b64}"'
                        )
                continue

            # 尝试使用搜索到的高清版本
            icon_used = False
            for search_result in search_results:
                temp_dir = Path("/tmp")
                temp_path = temp_dir / f"icon_downloaded_{label_clean}_{int(time.time())}.{'svg' if search_result['format'] == 'svg' else 'png'}"

                if icon_searcher.download_icon(search_result, str(temp_path)):
                    try:
                        # 转换为 base64
                        with open(temp_path, 'rb') as f:
                            icon_b64 = base64.b64encode(f.read()).decode("utf-8")

                        # 确定 MIME 类型
                        mime_type = "image/svg+xml" if search_result['format'] == 'svg' else "image/png"

                        # 在 SVG 中替换（寻找 icon 占位符）
                        placeholder_id = f'icon_{label_clean}'

                        # 查找并替换带有该 ID 的 image 元素
                        if f'id="{placeholder_id}"' in svg_content:
                            # 提取 href 属性并替换
                            svg_content = svg_content.replace(
                                f'id="{placeholder_id}"',
                                f'id="{placeholder_id}" xlink:href="data:{mime_type};base64,{icon_b64}"'
                            )
                            logger.info(f"✅ 使用高清 icon 替换 {label} (来自 {search_result['source']})")
                            replaced_count += 1
                            icon_used = True
                            break
                        else:
                            logger.warning(f"SVG 中未找到 icon 占位符: {placeholder_id}")
                    except Exception as e:
                        logger.error(f"处理高清 icon 失败: {e}")
                        continue
                    finally:
                        # 清理临时文件
                        try:
                            temp_path.unlink()
                        except:
                            pass

            if not icon_used and fallback_to_original:
                # 回退到原始 icon
                logger.info(f"回退到原始 icon: {label}")
                with open(nobg_path, 'rb') as f:
                    icon_b64 = base64.b64encode(f.read()).decode("utf-8")
                placeholder_id = f'icon_{label_clean}'
                if f'id="{placeholder_id}"' in svg_content:
                    svg_content = svg_content.replace(
                        f'id="{placeholder_id}"',
                        f'id="{placeholder_id}" xlink:href="data:image/png;base64,{icon_b64}"'
                    )

        except Exception as e:
            logger.error(f"处理 icon {label} 失败: {e}")
            if fallback_to_original:
                logger.info(f"回退到原始 icon: {label}")

    logger.info(f"Icon 替换完成，共替换 {replaced_count} 个高清 icon")

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(svg_content)

    return output_path


if __name__ == "__main__":
    # 测试代码
    logger.basicConfig(level=logging.INFO)

    # 测试 CLIP 搜索器
    if HAS_CLIP:
        searcher = CLIPIconSearcher()
        # 加载示例 icon
        # icon_img = Image.open("test_icon.png")
        # results = searcher.search(icon_img, "robot")
        # print(results)
