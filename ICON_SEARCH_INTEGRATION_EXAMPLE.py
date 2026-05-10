"""
示例：如何将 icon_search 集成到 autofigure2.py

这个文件展示了最小化改动的集成方式。
实际集成时，复制这些片段到 autofigure2.py 的相应位置。
"""

# ============================================================================
# 第一步：添加到 autofigure2.py 的 import 部分（顶部）
# ============================================================================

# 在现有的 import 后添加：
try:
    from icon_search import HybridIconSearcher, replace_icons_with_searched
    HAS_ICON_SEARCH = True
except ImportError:
    HAS_ICON_SEARCH = False
    print("Warning: icon_search 模块未安装，icon 搜索功能不可用。")


# ============================================================================
# 第二步：添加 CLI 参数（在 argparse 的参数定义部分）
# ============================================================================

def add_icon_search_arguments(parser):
    """添加 icon 搜索相关的 CLI 参数"""

    icon_search_group = parser.add_argument_group("Icon Search Options (advanced)")

    icon_search_group.add_argument(
        "--enable_icon_search",
        action="store_true",
        default=False,
        help="启用网络 icon 搜索，使用高清版本替换生成的 icon（实验性功能）"
    )

    icon_search_group.add_argument(
        "--disable_icon_search",
        action="store_true",
        default=False,
        help="禁用 icon 搜索，使用原始流程"
    )

    icon_search_group.add_argument(
        "--enable_iconfinder",
        action="store_true",
        default=False,
        help="启用 Iconfinder API（需要 API key）"
    )

    icon_search_group.add_argument(
        "--iconfinder_api_key",
        type=str,
        default="",
        help="Iconfinder API key（从 https://www.iconfinder.com/api/ 获取）"
    )

    icon_search_group.add_argument(
        "--icon_search_top_k",
        type=int,
        default=5,
        help="icon 搜索返回的候选数量（默认 5）"
    )

    icon_search_group.add_argument(
        "--icon_search_fallback",
        action="store_true",
        default=True,
        help="搜索失败时回退到原始 icon（默认启用）"
    )


# ============================================================================
# 第三步：修改 main() 函数中的参数处理部分
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description="AutoFigure2 - SVG 生成和优化")

    # ... 现有的参数定义 ...

    # 添加 icon 搜索参数
    add_icon_search_arguments(parser)

    args = parser.parse_args()

    # ... 现有的参数验证 ...

    # Icon 搜索参数处理
    enable_icon_search = args.enable_icon_search and not args.disable_icon_search
    enable_iconfinder = args.enable_iconfinder and HAS_ICON_SEARCH
    iconfinder_key = args.iconfinder_api_key or os.getenv("ICONFINDER_API_KEY", "")

    if enable_iconfinder and not iconfinder_key:
        print("警告: --enable_iconfinder 已指定但未提供 API key，将跳过 Iconfinder")
        enable_iconfinder = False

    # ... 调用 pipeline ...


# ============================================================================
# 第四步：修改 pipeline 函数或 main 中的执行部分
# ============================================================================

def pipeline_with_icon_search(
    method_text: str = "",
    method_file: str = "",
    input_figure_path: str = "",
    output_dir: str = "./output",
    provider: str = "openrouter",
    api_key: str = "",
    base_url: str = "",
    # ... 现有参数 ...
    enable_icon_search: bool = False,
    enable_iconfinder: bool = False,
    iconfinder_key: str = "",
    icon_search_top_k: int = 5,
    # ... 其他 ...
):
    """
    完整管道 - 支持 icon 搜索
    """

    # ... 步骤 1-4 的现有代码 ...

    # ===== 步骤 5：图标替换 =====

    print("\n" + "=" * 60)
    print("步骤五：图标替换到 SVG")
    print("=" * 60)

    # 判断是否使用 icon 搜索
    if enable_icon_search and HAS_ICON_SEARCH:
        print("启用 icon 搜索...")

        try:
            # 初始化 icon 搜索器
            icon_searcher = HybridIconSearcher(
                use_clip=True,  # CLIP 总是启用
                use_iconfinder=enable_iconfinder,
                iconfinder_key=iconfinder_key
            )

            # 使用增强的替换函数
            final_svg_path = replace_icons_with_searched(
                svg_path=template_svg_path,
                icon_infos=icon_infos,
                icon_searcher=icon_searcher,
                output_path=final_svg_path,
                enable_search=True,
                fallback_to_original=True
            )

            print(f"✅ Icon 搜索和替换完成")

        except Exception as e:
            print(f"❌ Icon 搜索失败: {e}")
            print("回退到原始 icon 替换...")

            # 回退到原始函数
            final_svg_path = replace_icons_in_svg(
                template_svg_path=template_svg_path,
                icon_infos=icon_infos,
                output_path=final_svg_path
            )

    else:
        # 使用原始的 icon 替换流程
        if enable_icon_search and not HAS_ICON_SEARCH:
            print("⚠️ Icon 搜索模块未安装，使用原始流程")

        final_svg_path = replace_icons_in_svg(
            template_svg_path=template_svg_path,
            icon_infos=icon_infos,
            output_path=final_svg_path
        )

    # ... 步骤 6+ 的现有代码 ...

    return final_svg_path


# ============================================================================
# 第五步：更新 requirements.txt（可选）
# ============================================================================

"""
在 requirements.txt 中添加：

# 可选：icon 搜索功能
# 取消注释以启用
# clip-vit
# torch
# torchvision
# faiss-cpu  # 或 faiss-gpu
"""


# ============================================================================
# 第六步：使用示例
# ============================================================================

if __name__ == "__main__":
    # 示例 1：启用 CLIP icon 搜索
    print("示例 1: 使用 CLIP icon 搜索")
    print("-" * 60)
    print("""
    python autofigure2.py \\
      --method_file paper.txt \\
      --output_dir outputs/with_icon_search \\
      --provider gemini \\
      --api_key GEMINI_KEY \\
      --enable_icon_search
    """)

    # 示例 2：启用 CLIP + Iconfinder
    print("\n示例 2: 使用 CLIP + Iconfinder icon 搜索")
    print("-" * 60)
    print("""
    python autofigure2.py \\
      --method_file paper.txt \\
      --output_dir outputs/with_iconfinder \\
      --provider gemini \\
      --api_key GEMINI_KEY \\
      --enable_icon_search \\
      --enable_iconfinder \\
      --iconfinder_api_key "your_api_key_here"
    """)

    # 示例 3：禁用 icon 搜索
    print("\n示例 3: 禁用 icon 搜索（原始流程）")
    print("-" * 60)
    print("""
    python autofigure2.py \\
      --method_file paper.txt \\
      --output_dir outputs/original \\
      --provider gemini \\
      --api_key GEMINI_KEY \\
      --disable_icon_search
    """)

    # 示例 4：导入现有图片 + icon 搜索
    print("\n示例 4: 导入现有图片 + icon 搜索")
    print("-" * 60)
    print("""
    python autofigure2.py \\
      --input_figure_path my_figure.png \\
      --output_dir outputs/import_with_search \\
      --provider gemini \\
      --api_key GEMINI_KEY \\
      --enable_icon_search
    """)


# ============================================================================
# 第七步：Docker 支持（可选）
# ============================================================================

"""
如果要在 Docker 中启用 icon 搜索，修改 Dockerfile：

FROM python:3.11-slim

# ... 现有的设置 ...

# 安装 icon 搜索依赖（可选）
RUN pip install --no-cache-dir \\
    clip-vit \\
    torch \\
    torchvision \\
    faiss-cpu

# ... 现有的设置 ...

然后在 .env 中设置：
ENABLE_ICON_SEARCH=true
ICONFINDER_API_KEY=your_key_here
"""


# ============================================================================
# 第八步：Web UI 集成（可选）
# ============================================================================

"""
在 server.py 的 /api/generate 端点中添加参数：

@app.post("/api/generate")
async def generate(
    request: GenerateRequest,
    background_tasks: BackgroundTasks,
):
    # ... 现有代码 ...

    # 解析 icon 搜索参数（从 Web UI 传来）
    enable_icon_search = request.enable_icon_search  # 添加到 GenerateRequest
    enable_iconfinder = request.enable_iconfinder
    iconfinder_key = request.iconfinder_api_key or os.getenv("ICONFINDER_API_KEY")

    # 调用 pipeline
    job_id = pipeline_with_icon_search(
        method_text=request.method_text,
        # ... 其他参数 ...
        enable_icon_search=enable_icon_search,
        enable_iconfinder=enable_iconfinder,
        iconfinder_key=iconfinder_key,
    )

    # ... 返回响应 ...
"""
