"""Render the interactive figures for the Ascend 910B and 910C pages.

Usage: python scripts/ascend_diagrams.py
"""

from contextlib import contextmanager
from html import escape
from pathlib import Path
import re


CANN = "https://www.hiascend.com/en-sg/document/detail/en/CANNCommunityEdition/910/programug/Ascendcopdevg/docs/en/guide/programming_guide/advanced_programming/hardware_implementation/basic_architecture.md"
SCAN = "https://arxiv.org/html/2505.15112#S3.SS1"
TOPO = "https://www.hiascend.com/doc_center/source/zh/HDK/2610/A2/A2npu/npusmi_0072.html"
MIX = "https://ascendnpu-ir.readthedocs.io/en/latest/sources/developer_guide/features/CV/CVOptimization.html#architecture"
A3_TOPO = "https://www.hiascend.com/doc_center/source/zh/HDK/2610/A3/A3npu/npusmia3_0072.html"
CLOUDMATRIX = "https://arxiv.org/html/2506.12708v2#S3.SS3.SSS1"
XDEEPSERVE = "https://arxiv.org/html/2508.02520#S2.SS2"

# The first value follows the website theme. The fallback is used in SVG downloads.
COLORS = {
    "paper": ("--kC", "#fbfcfd"), "white": ("--kE", "#fff"),
    "soft": ("--kx", "#f1f2f4"), "ink": ("--ka", "#202124"),
    "muted": ("--kc", "#59616d"), "line": ("--kn", "#9aa5b1"),
    "faint": ("--ko", "#d5d9df"), "blue": ("--ke", "#2469bd"),
    "blue-bg": ("--ku", "#e3ecf8"), "cube": ("--kg", "#996513"),
    "cube-bg": ("--kt", "#fdf3dc"), "vector": ("--kd", "#147554"),
    "vector-bg": ("--kq", "#e3f5ee"), "fabric": ("--kf", "#b34f29"),
    "fabric-bg": ("--ky", "#fdeee6"), "dram": ("--kj", "#594aa2"),
    "dram-bg": ("--kA", "#ece9f7"),
}


def color(key):
    if key == "none":
        return "none"
    variable, fallback = COLORS[key]
    return f"var({variable},{fallback})"


class Diagram:
    def __init__(self, key):
        self.key = key
        self.parts = []

    @contextmanager
    def layer(self, paths, *, reveal=False):
        attrs = ' visibility="hidden" data-reveal=""' if reveal else ''
        self.parts.append(f'<g data-paths="{paths}"{attrs}>')
        yield
        self.parts.append("</g>")

    def box(self, x, y, w, h, fill="white", border="line", radius=6):
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{color(fill)}" stroke="{color(border)}"/>'
        )

    def label(self, x, y, content, size=14, weight=400, tone="ink", anchor="start"):
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{color(tone)}">{escape(content)}</text>'
        )

    def wire(self, route, tone="line", *, arrow=False, dash=False, start=False, width=1.7):
        attrs = ""
        if arrow:
            attrs += f' marker-end="url(#{self.key}-{tone}-end)"'
        if start:
            attrs += f' marker-start="url(#{self.key}-{tone}-start)"'
        if dash:
            attrs += ' stroke-dasharray="5 4"'
        self.parts.append(
            f'<path d="{route}" fill="none" stroke="{color(tone)}" stroke-width="{width}" '
            f'stroke-linejoin="round"{attrs}/>'
        )

    def node(self, x, y, w, title, detail="", fill="white", border="line", h=49):
        self.box(x, y, w, h, fill, border, radius=4)
        self.label(x + w / 2, y + (20 if detail else h / 2 + 5), title, 15, 650, anchor="middle")
        if detail:
            self.label(x + w / 2, y + 38, detail, 12, tone="muted", anchor="middle")

    def panel(self, x, y, w, h, title, fill="paper", border="line"):
        self.box(x, y, w, h, fill, border, radius=8)
        self.label(x + 16, y + 27, title, 17, 650)

    def finish(self, title, desc, height):
        markers = []
        for tone in ("line", "blue", "cube", "vector", "fabric", "dram"):
            for side, ref_x, triangle in (
                ("end", 8, "M0 0 L9 4 L0 8 Z"),
                ("start", 1, "M9 0 L0 4 L9 8 Z"),
            ):
                markers.append(
                    f'<marker id="{self.key}-{tone}-{side}" viewBox="0 0 9 8" '
                    f'refX="{ref_x}" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
                    f'<path d="{triangle}" fill="{color(tone)}"/></marker>'
                )
        title_id = f"{self.key}-title"
        desc_id = f"{self.key}-desc"
        body = "\n  ".join(self.parts)
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" class="fig-svg" '
            f'viewBox="0 0 1100 {height}" role="img" aria-labelledby="{title_id} {desc_id}" '
            'font-family="Inter, Microsoft YaHei, Noto Sans SC, sans-serif">\n'
            f'  <title id="{title_id}">{escape(title)}</title>\n'
            f'  <desc id="{desc_id}">{escape(desc)}</desc>\n'
            f'  <defs>{"".join(markers)}</defs>\n'
            f'  <rect width="1100" height="{height}" fill="{color("white")}"/>\n'
            f'  {body}\n</svg>'
        )


def chip_diagram(host_read, host_write, peer_value):
    d = Diagram("b910-chip")
    d.panel(23, 18, 728, 584, "Ascend 910B4-1 · 单设备")
    d.label(735, 45, "AIC-C-220 / NpuArch 2201", 13, 600, "muted", "end")
    with d.layer("compute"):
        d.node(43, 66, 188, "AI CPU ×6", "平台配置", "soft")
        d.node(245, 66, 229, "任务调度", "FFTS+（SDK 配置）", "soft")

    with d.layer("host peer"):
        d.node(488, 66, 243, "主机与卡间接口", "主机传输 / HCCS 可达", "fabric-bg", "fabric")

    with d.layer("compute"):
        d.wire("M359 115 V135", arrow=True, dash=True)
        d.label(45, 156, "20 组计算资源", 16, 650)
        d.label(731, 156, "每组 1 Cube（AIC）+ 2 Vector（AIV）", 13, 550, "muted", "end")

        for group in range(20):
            x = 43 + group % 5 * 139
            y = 173 + group // 5 * 75
            d.box(x, y, 132, 67, "paper", "faint", radius=4)
            d.node(x + 5, y + 5, 122, "AIC", fill="cube-bg", border="cube", h=25)
            d.node(x + 5, y + 35, 58, "AIV", fill="vector-bg", border="vector", h=25)
            d.node(x + 69, y + 35, 58, "AIV", fill="vector-bg", border="vector", h=25)

        d.label(45, 487, "20 AIC + 40 AIV · 设备查询", 13, 550, "muted")
        d.label(731, 487, "示意排列，不标物理位置或核编号", 12, tone="muted", anchor="end")

    with d.layer("memory"):
        d.node(43, 514, 688, "共享 L2 Cache · 168 MiB", "配置值 176,160,768 B", "blue-bg", "blue", h=63)

    with d.layer("compute memory"):
        d.wire("M387 495 V513", "blue", arrow=True, start=True)

    with d.layer("host"):
        d.wire("M731 91 H780 V85 H798", "fabric", arrow=True, start=True)

    with d.layer("peer"):
        d.wire("M731 104 H765 V268 H798", "fabric", arrow=True, start=True)

    with d.layer("memory"):
        d.wire("M731 545 H798", "dram", arrow=True, start=True)

    with d.layer("host"):
        d.panel(798, 23, 278, 120, "主机 CPU / 内存", "soft")
        d.label(814, 80, f"主机 → NPU  {host_read:.1f} GB/s", 14, 650)
        d.label(814, 104, f"NPU → 主机  {host_write:.1f} GB/s", 14, 650)
        d.label(814, 126, "实测 · 64 MiB pinned 内存", 12, tone="muted")

    with d.layer("peer"):
        d.panel(798, 179, 278, 223, "八卡节点 · HCCS", "fabric-bg", "fabric")
        d.label(814, 230, "本卡与其他 7 张卡经 HCCS 可达", 13)
        d.label(814, 253, "查询 · 7 条链路条目 / 每条 4 lane", 12, tone="muted")
        for i in range(8):
            d.node(814 + i % 4 * 61, 266 + i // 4 * 31, 55, "NPU",
                   fill="white", border="faint", h=24)
        d.label(814, 353, f"实测 · 跨卡框架复制 {peer_value:.2f} GB/s", 12, 600)
        d.label(814, 377, "拓扑来自查询，复制的实际链路待确认", 12, tone="muted")

    with d.layer("memory"):
        d.panel(798, 465, 278, 137, "本卡 HBM", "dram-bg", "dram")
        d.label(814, 527, "65,536 MB", 24, 700)
        d.label(814, 551, "管理工具报告容量", 12, tone="muted")

    return d.finish(
        "Ascend 910B4-1 整卡逻辑结构",
        "单设备共 20 个 Cube 核和 40 个 Vector 核，图以 20 个一比二逻辑组合呈现。"
        "整卡视图包含共享 L2、HBM、主机传输和八卡 HCCS 可达关系。",
        625,
    )


def compute_diagram(model, aic, aiv):
    d = Diagram(f"ascend-{model.lower()}-core")
    d.box(23, 21, 1054, 104, "blue-bg", "blue")
    d.label(42, 49, "GM 地址空间", 17, 650)
    d.label(42, 70, "HBM 后备 · L2 缓存 GM 访问", 12, tone="muted")
    d.label(1057, 49, "共享地址空间 / 按需显式搬入核内缓冲", 12, tone="muted", anchor="end")
    d.box(23, 152, 530, 482, "paper", "cube", radius=8)
    d.box(570, 152, 507, 482, "paper", "vector", radius=8)
    with d.layer("cube mix control"):
        d.label(171, 179, "AIC · Cube 核", 17, 650)
        d.label(535, 179, f"每 die {aic} 个", 12, tone="muted", anchor="end")
    with d.layer("vector mix control"):
        d.label(724, 179, "AIV · Vector 核", 17, 650)
        d.label(1011, 179, f"每 die {aiv} 个", 12, tone="muted", anchor="end")

    with d.layer("control"):
        d.node(172, 192, 80, "ICache", fill="soft", border="faint", h=45)
        d.node(272, 192, 244, "Scalar", "执行 Scalar 指令，分发其他指令", "soft", "faint", h=45)
        d.wire("M149 125 V215 H172", "dram", arrow=True, dash=True)
        d.wire("M252 215 H272", "dram", arrow=True, dash=True)
        d.node(724, 192, 80, "ICache", fill="soft", border="faint", h=45)
        d.node(824, 192, 186, "Scalar", "执行 Scalar 指令，分发其他指令", "soft", "faint", h=45)
        d.wire("M700 125 V215 H724", "dram", arrow=True, dash=True)
        d.wire("M804 215 H824", "dram", arrow=True, dash=True)

    with d.layer("cube mix"):
        d.wire("M119 125 V283 H171", "blue", arrow=True)
        d.label(112, 269, "MTE2", 12, 650, anchor="end")
        d.node(171, 259, 239, "L1 Buffer", "512 KiB · A、B 矩阵块", "blue-bg", "blue")
        d.wire("M232 308 V338", "cube", arrow=True)
        d.wire("M347 308 V338", "cube", arrow=True)
        d.label(290, 327, "MTE1", 12, 650, anchor="middle")
        d.node(171, 338, 116, "L0A", "64 KiB · A", "cube-bg", "cube")
        d.node(294, 338, 116, "L0B", "64 KiB · B", "cube-bg", "cube")
        d.wire("M229 387 V411", "cube", arrow=True)
        d.wire("M352 387 V411", "cube", arrow=True)
        d.node(171, 411, 239, "Cube · Mmad", "C ← A × B + C", "cube-bg", "cube")
        d.wire("M290 460 V482", "cube", arrow=True)
        d.node(171, 482, 239, "L0C", "128 KiB · 累加结果", "blue-bg", "blue")
        d.wire("M383 482 H425 V437 H410", "cube", arrow=True)
        d.label(431, 475, "C 累加反馈", 11.5, tone="muted")
        d.wire("M290 531 V553", "cube", arrow=True)
        d.node(171, 553, 239, "FixPipe", "结果布局转换与可选后处理", "cube-bg", "cube")
        d.wire("M171 578 H67 V125", "blue", arrow=True)
        d.label(80, 559, "写回 GM", 12, 550)

    with d.layer("cube"):
        d.wire("M410 578 H530 V283 H410", "cube", arrow=True, dash=True)
        d.label(470, 270, "可选写回 L1", 12, 600, "muted", "middle")
        d.node(438, 338, 78, "BT", "偏置", "soft", "faint", h=43)
        d.wire("M477 381 V420 H410", "cube", arrow=True, dash=True)
        d.node(438, 508, 78, "FP", "后处理参数", "soft", "faint", h=43)
        d.wire("M477 551 V564 H410", "cube", arrow=True, dash=True)

    with d.layer("vector mix"):
        d.wire("M661 125 V328 H724", "blue", arrow=True)
        d.label(654, 309, "MTE2", 12, 650, anchor="end")
        d.box(724, 260, 286, 132, "blue-bg", "blue")
        d.label(867, 285, "Unified Buffer · 192 KiB / AIV", 15, 650, anchor="middle")
        d.node(737, 302, 124, "输入块", fill="white", border="faint", h=60)
        d.node(873, 302, 124, "结果块", fill="white", border="faint", h=60)
        d.wire("M799 362 V450", "vector", arrow=True)
        d.wire("M935 450 V362", "vector", arrow=True)
        d.node(759, 450, 216, "Vector", "逐元素 / 转换 / 归约", "vector-bg", "vector")
        d.wire("M1010 331 H1036 V125", "blue", arrow=True)
        d.label(1029, 254, "MTE3", 12, 650, anchor="end")
        d.label(867, 540, "输入与结果分区位于同一个 UB", 12, tone="muted", anchor="middle")

    with d.layer("mix"):
        d.wire("M67 125 V99 H377", "fabric", arrow=True)
        d.wire("M600 99 H661 V125", "fabric", arrow=True)
        d.node(377, 83, 223, "Cube → Vector 的 GM 工作区",
               fill="fabric-bg", border="fabric", h=31)

    with d.layer("control", reveal=True):
        d.wire("M394 237 V278 M107 278 H459", "dram", dash=True)
        d.wire("M917 237 V278 M674 278 H969", "dram", dash=True)
        for x, name, task in [
            (107, "MTE2", "GM 搬入"), (224, "MTE1", "矩阵块搬运"),
            (341, "M", "Cube 计算"), (458, "FIX", "矩阵结果搬出"),
            (674, "MTE2", "GM 搬入"), (821, "V", "Vector 计算"), (968, "MTE3", "UB 写回"),
        ]:
            d.wire(f"M{x} 278 V302", "dram", arrow=True, dash=True)
            d.node(x - 50, 302, 100, name, task, "soft", "dram", h=52)
        d.label(62, 411, "跨队列依赖示例 · AIC", 14, 650)
        d.node(62, 431, 137, "MTE1 · SetFlag", "矩阵块搬运完成", "white", "dram", h=52)
        d.wire("M199 457 H228", "dram", arrow=True, dash=True)
        d.node(228, 431, 98, "事件", fill="dram-bg", border="dram", h=52)
        d.wire("M326 457 H355", "dram", arrow=True, dash=True)
        d.node(355, 431, 155, "M · WaitFlag", "允许消费矩阵块", "white", "dram", h=52)
        d.label(618, 411, "跨队列依赖示例 · AIV", 14, 650)
        d.node(618, 431, 137, "MTE2 · SetFlag", "UB 输入就绪", "white", "dram", h=52)
        d.wire("M755 457 H784", "dram", arrow=True, dash=True)
        d.node(784, 431, 75, "事件", fill="dram-bg", border="dram", h=52)
        d.wire("M859 457 H888", "dram", arrow=True, dash=True)
        d.node(888, 431, 145, "V · WaitFlag", "允许读取 UB", "white", "dram", h=52)
        d.node(257, 547, 586, "同一队列 · PipeBarrier",
               "等待前序指令的读写完成后，再放行后续指令", "soft", "dram", h=56)

    d.wire("M33 658 H66", "blue", arrow=True)
    d.label(77, 662, "GM 数据搬运", 12, tone="muted")
    d.wire("M210 658 H243", "dram", arrow=True, dash=True)
    d.label(254, 662, "指令通路", 12, tone="muted")
    d.wire("M357 658 H390", "cube", arrow=True, dash=True)
    d.label(401, 662, "可选数据流", 12, tone="muted")
    d.wire("M504 658 H537", "fabric", arrow=True)
    d.label(548, 662, "跨核交接的典型路径", 12, tone="muted")
    return d.finish(
        f"Ascend {model} 核内计算与搬运流水",
        "左边是独立的 AIC 矩阵流水，右边是 AIV 向量流水。顶部是 GM 和 Cube 到 Vector 的工作区交接。"
        "紫色虚线表示两类核各自从 GM 取指，经 ICache 进入 Scalar。",
        682,
    )


def memory_diagram(latencies, copies, host, peers):
    d = Diagram("b910-memory")
    with d.layer("buffers mte"):
        d.panel(23, 19, 553, 231, "每核显式管理的缓冲", "paper")

    with d.layer("buffers"):
        d.box(39, 61, 331, 151, "cube-bg", "cube")
        d.label(52, 85, "AIC · 20 核", 14, 650)
        d.node(51, 96, 306, "L1 Buffer · 512 KiB", fill="white", border="faint", h=34)
        for x, title, detail in [(51, "L0A", "64 KiB"), (155, "L0B", "64 KiB"), (259, "L0C", "128 KiB")]:
            d.node(x, 143, 98, title, detail, "white", "faint", h=55)

    with d.layer("buffers mte"):
        d.box(384, 61, 176, 151, "vector-bg", "vector")
        d.label(398, 85, "AIV · 40 核", 14, 650)
        d.node(396, 105, 152, "UB", "192 KiB / AIV", "white", "faint", h=61)
        d.label(398, 193, "Vector 输入 / 输出", 12, tone="muted")
        d.label(39, 234, "容量依据 910B4-1 平台配置", 12, tone="muted")

    with d.layer("buffers"):
        d.wire("M205 251 V281", "blue", arrow=True, start=True)

    with d.layer("buffers mte"):
        d.wire("M473 251 V281", "blue", arrow=True, start=True)

    with d.layer("buffers mte hbm"):
        d.panel(23, 283, 553, 82, "共享 L2 Cache · 168 MiB", "blue-bg", "blue")
        d.label(39, 335, "透明缓存 · 设备属性显示 168 MB，配置值为 176,160,768 B", 12, tone="muted")
        d.wire("M284 365 V395", "dram", arrow=True, start=True)
        d.panel(23, 397, 553, 88, "本地 HBM · 65,536 MB", "dram-bg", "dram")
        d.label(39, 450, "管理工具报告容量", 12, tone="muted")

    with d.layer("mte"):
        d.panel(596, 19, 481, 244, "单 AIV · GM → UB 依赖搬运")
        d.label(613, 68, "32 B / 次 · 4 KiB 步距 · 64 组中位数", 12, tone="muted")
        d.label(613, 94, "地址跨度", 12, 600)
        d.label(1058, 94, "净耗时", 12, 600, anchor="end")
        for i, (window, value) in enumerate(latencies):
            y = 115 + i * 22
            d.label(613, y + 4, f"{window} MiB", 12)
            d.wire(f"M699 {y} H975", "faint", width=5)
            d.wire(f"M699 {y} H{699 + value * 276 / 220:.1f}", "blue", width=5)
            d.label(1058, y + 4, f"{value:.1f} ns", 12, 650, anchor="end")
        d.label(613, 240, "时间含搬运与同步，单级缓存命中延迟另需测量", 12, tone="muted")

    with d.layer("hbm"):
        d.panel(596, 280, 481, 205, "设备内复制 · 单份有效载荷")
        d.label(613, 331, "Tensor.copy_ · 工作集为单个张量大小", 12, tone="muted")
        for i, (size, value) in enumerate(copies):
            y = 357 + i * 36
            d.label(614, y + 4, f"{size} MiB", 13)
            d.wire(f"M699 {y} H975", "faint", width=5)
            d.wire(f"M699 {y} H{699 + value * 276 / 700:.1f}", "dram", width=5)
            d.label(1058, y + 4, f"{value:.1f} GB/s", 13, 650, anchor="end")
        d.label(613, 466, "不同大小的缓存影响见工作集扫描", 12, tone="muted")

    with d.layer("host"):
        d.panel(23, 507, 514, 123, "主机路径 · pinned 内存", "soft")
        d.label(41, 562, f"64 MiB：H2D {host['H2D']:.1f} GB/s · D2H {host['D2H']:.1f} GB/s", 14, 650)
        d.label(41, 588, "复制方向以 NPU 为参照", 12, tone="muted")
    with d.layer("peer"):
        d.panel(553, 507, 524, 123, "卡间路径 · 256 MiB 框架复制", "fabric-bg", "fabric")
        d.label(571, 562, f"正向 {peers[0]:.2f} GB/s · 反向 {peers[1]:.2f} GB/s", 14, 650)
        d.label(571, 588, "拓扑查询显示 HCCS 可达。框架复制的实际链路待确认。", 12, tone="muted")

    return d.finish(
        "Ascend 910B 存储层次、访问时间与互连",
        "左侧是显式缓冲、共享 L2 和本卡 HBM。右侧显示既有的 GM 到 UB 依赖搬运时间与设备内复制。"
        "底部列出主机和跨卡框架复制结果。",
        653,
    )


def chip_910c():
    d = Diagram("ascend-910c-chip")
    d.panel(23, 18, 1054, 330, "Ascend 910C · 一个模组，两个计算 die")
    d.label(1058, 45, "AIC-C-220 / NpuArch 2201", 13, 600, "muted", "end")
    for x, name in [(43, "Die 0"), (679, "Die 1")]:
        d.panel(x, 67, 378, 260, name, "white")
        with d.layer("compute"):
            d.node(x + 14, 107, 167, "24 AIC", "Cube 矩阵运算", "cube-bg", "cube", h=54)
            d.node(x + 197, 107, 167, "48 AIV", "Vector 向量运算", "vector-bg", "vector", h=54)
            d.label(x + 189, 186, "AI CPU ×6 · FFTS+ 调度", 12, tone="muted", anchor="middle")
        with d.layer("compute memory"):
            d.wire(f"M{x + 99} 162 V202", "blue", arrow=True, start=True)
            d.wire(f"M{x + 281} 162 V202", "blue", arrow=True, start=True)
        with d.layer("memory"):
            d.node(x + 14, 203, 350, "L2 Cache · 192 MB", fill="blue-bg", border="blue", h=41)
            d.wire(f"M{x + 189} 244 V268", "dram", arrow=True, start=True)
            d.node(x + 14, 268, 350, "HBM · 65,536 MiB", "本 die 容量 · 1600 MHz",
                   "dram-bg", "dram", h=48)

    with d.layer("sio"):
        d.label(550, 131, "SIO · 同模组", 16, 650, anchor="middle")
        d.wire("M421 165 H679", "fabric", arrow=True, start=True, width=2.3)
        d.label(550, 193, "单向实测 178 GB/s", 13, 650, anchor="middle")
        d.label(550, 215, "论文链路标称 270 GB/s / 方向", 12, tone="muted", anchor="middle")
    with d.layer("host"):
        d.wire("M232 348 V391", "line", arrow=True, start=True, dash=True)
        d.panel(23, 392, 422, 105, "主机内存 · pinned", "soft")
        d.label(39, 448, "主机 → die 59 GB/s · die → 主机 42 GB/s", 14, 650)
        d.label(39, 478, "复制实测 · 虚线表示逻辑路径", 12, tone="muted")
    with d.layer("switch"):
        d.wire("M868 348 V391", "fabric", arrow=True, start=True)
        d.panel(529, 392, 547, 105, "HCCS_SW · 跨模组交换", "fabric-bg", "fabric")
        d.label(548, 448, "跨模组复制 · 单向实测 137 GB/s", 14, 650)
        d.label(548, 478, "交换机连接不同模组", 12, tone="muted")

    d.label(24, 531, "按逻辑连接绘制 · 核数与 HBM 容量均按单 die", 12, tone="muted")
    return d.finish(
        "Ascend 910C 双 die 模组与节点互连",
        "模组内两个 die 通过 SIO 相连，各自包含 24 个 Cube 核、48 个 Vector 核、L2 和 HBM。"
        "模组间由 HCCS 交换机连接。图中标注 SIO、HCCS 和主机复制带宽。",
        551,
    )


def memory_910c():
    d = Diagram("ascend-910c-memory")
    d.panel(23, 18, 550, 458, "单 die 存储结构", "paper")
    with d.layer("buffers"):
        d.panel(41, 64, 282, 155, "AIC ×24 · 显式管理", "cube-bg", "cube")
        d.node(56, 104, 252, "L1 Buffer · 512 KiB", fill="white", border="faint", h=37)
        for x, title, detail in [(56, "L0A", "64 KiB"), (143, "L0B", "64 KiB"), (230, "L0C", "128 KiB")]:
            d.node(x, 154, 78, title, detail, "white", "faint", h=52)
        d.wire("M182 220 V269", "blue", arrow=True, start=True)
    with d.layer("buffers mte"):
        d.panel(337, 64, 217, 155, "AIV ×48 · 显式管理", "vector-bg", "vector")
        d.node(352, 104, 187, "UB · 192 KiB / AIV", "依赖读约 13 ns", "white", "faint", h=53)
        d.label(354, 189, "MTE2 搬入 · MTE3 写回", 13, 600)
        d.wire("M445 220 V269", "blue", arrow=True, start=True)
    with d.layer("buffers scalar mte hbm fabric"):
        d.panel(41, 270, 513, 68, "共享 L2 · 192 MB", "blue-bg", "blue")
        d.label(58, 319, "标量依赖读 86–91 ns · MTE2 只读 5.33 TB/s", 13, 600)
    with d.layer("scalar mte hbm fabric"):
        d.wire("M298 338 V377", "dram", arrow=True, start=True)
        d.panel(41, 378, 513, 78, "本地 HBM · 65,536 MiB", "dram-bg", "dram")
        d.label(58, 431, "只读 1.56 TB/s · copy 1.28 TB/s · 持续 2 秒 1.23 TB/s", 13, 600)

    with d.layer("scalar"):
        d.panel(592, 18, 485, 192, "标量 pointer chasing · 128 B 随机环")
        d.label(610, 74, "≤16 KB", 13, 650)
        d.label(1057, 74, "2.8 ns · 标量数据缓存", 13, anchor="end")
        d.label(610, 117, "64 KB–128 MB", 13, 650)
        d.label(1057, 117, "86–91 ns · L2", 13, anchor="end")
        d.label(610, 160, "384–512 MB", 13, 650)
        d.label(1057, 160, "155–165 ns · HBM", 13, anchor="end")
        for y, low, high in [(88, 2.8, 2.8), (131, 86, 91), (174, 155, 165)]:
            d.wire(f"M610 {y} H1057", "faint", width=4)
            d.wire(f"M610 {y} H{610 + 2.2 * low:.1f}", "blue", width=5)
            d.wire(f"M{610 + 2.2 * low:.1f} {y} H{610 + 2.2 * high:.1f}", "blue", width=2)

    with d.layer("mte"):
        d.panel(592, 224, 485, 145, "GM → UB · 依赖搬运")
        d.label(610, 277, "原测块大小 32 B / 512 B / 8 KB / 64 KB", 13, 600)
        d.label(610, 299, "对应 128 / 259 / 354 / 456 ns", 13)
        d.label(610, 329, "复测 32 B · 1–512 MiB 地址跨度：139.7–192.4 ns", 13, 600)
        d.label(610, 351, "各档中位数 · 包含地址依赖与同步开销", 12, tone="muted")
    with d.layer("hbm"):
        d.panel(592, 383, 485, 93, "HBM 流量 · 256 MiB 设备内复制")
        d.label(610, 435, "复测 630.5 GB/s 有效载荷 · 合计读写约 1.26 TB/s", 13, 650)
        d.label(610, 457, "两种带宽按不同的字节计数口径表示", 12, tone="muted")
    with d.layer("fabric"):
        d.wire("M187 513 V476", "fabric", arrow=True)
        d.wire("M409 476 V513", "fabric", arrow=True)
        d.panel(23, 514, 550, 95, "片外可达 · SIO / HCCS_SW", "fabric-bg", "fabric")
        d.label(41, 567, "同模组 178 GB/s · 跨模组 137 GB/s（原测单向）", 13, 650)
        d.label(41, 591, "双向复测的带宽与口径见实测摘要", 12, tone="muted")
        d.panel(592, 514, 485, 95, "主机路径 · pinned 内存", "soft")
        d.label(610, 567, "原测 H2D 59 GB/s · D2H 42 GB/s", 13, 650)
        d.label(610, 591, "复测 64 MiB：H2D 59.1 GB/s · D2H 41.4 GB/s", 12, tone="muted")
    return d.finish(
        "Ascend 910C 单 die 存储层级与访问实测",
        "左侧区分 AIC、AIV 显式管理的缓冲和共享 L2、HBM。右侧分别展示标量访问、依赖搬运和设备复制。"
        "底部列出 SIO、HCCS_SW 与主机传输观测。",
        628,
    )


CORE_910B = (
    ("overview", "总览", "AIC 与 AIV 有各自的取指、调度和片上缓冲。",
     "蓝线标出 GM 读写。橙线标出 Cube 结果经 GM 工作区交给 Vector 的路径。"),
    ("cube", "Cube 矩阵乘", "MTE2 把矩阵块搬到 L1，MTE1 再分别填入 L0A 和 L0B。",
     "Mmad 使用 L0C 保存累加结果。FixPipe 可写回 GM 或 L1。可选参数从 L1 经 MTE1 到 BT、经 FixPipe 到 FP。"
     "本机 profile 中，MatMulV3 和 QuantBatchMatmulV3 均落在 AI_CORE。"),
    ("vector", "Vector 运算", "MTE2 把输入搬到 UB，Vector 读取输入块并把结果写回同一个 UB。",
     "MTE2、Vector、MTE3 通过事件安排消费和写回，MTE3 把结果搬回 GM。"
     "本机 profile 中，Axpy 和 TensorMove 均落在 AI_VECTOR_CORE。", .5),
    ("mix", "Cube → Vector", "Cube 的累加结果从 L0C 经 FixPipe 进入 GM 工作区，AIV 再通过 MTE2 装入 UB。",
     "GM 工作区中的数据可由 L2 承接。图示为编译器采用的一种 Cube 到 Vector 交接路径。"),
    ("control", "指令调度", "AIC 和 AIV 分别从 GM 经 ICache 取指，由各自的 Scalar 计算地址并分发指令。",
     "不同队列之间用 SetFlag / WaitFlag 管理依赖。PipeBarrier 约束同一流水中的读写顺序。"),
)


CHIP_910B = (
    ("overview", "总览", "单卡 20 AIC、40 AIV，共享 L2 与本卡 HBM。",
     "沿图右侧可查看主机复制和节点内 HCCS 可达关系。"),
    ("compute", "计算阵列", "AIC 和 AIV 独立调度，设备查询给出 20:40 的核数。",
     "每格按 1 AIC + 2 AIV 表示资源配比。FFTS+ 对应 SDK 的任务调度配置。"),
    ("memory", "L2 与 HBM", "L2 的平台配置为 176,160,768 B，即 168 MiB。",
     "HBM 管理工具报告 65,536 MB。"),
    ("host", "主机传输", "主机路径采用 64 MiB pinned 内存进行复制测量。",
     "单独计量两个方向，结果与工作集和复制方式绑定。", .7),
    ("peer", "HCCS 可达", "八卡拓扑查询中，每张卡经 HCCS 可达其他七张卡。",
     "查询报告 7 条链路条目，每条 4 lane。框架复制的实际物理路径仍待核对。", .7),
)

MEMORY_910B = (
    ("overview", "总览", "AIC 与 AIV 各自显式管理片上缓冲，GM 访问经过共享 L2。",
     "图中列出依赖搬运、设备内复制、主机复制和跨卡复制四种口径。"),
    ("buffers", "核内缓冲", "AIC 使用 L1、L0A/L0B/L0C。AIV 使用独立的 UB。",
     "kernel 显式发起搬运，缓冲容量取自 910B4-1 CANN 平台配置。"),
    ("mte", "GM → UB", "单 AIV 每次依赖搬运 32 B，地址步距 4 KiB。",
     "每档是 64 组净耗时的中位数，包含同步。独立缓存命中时延需要单独测量。", .53),
    ("hbm", "设备内复制", "Tensor.copy_ 按一次复制的单份有效载荷计量。",
     "128、256、512 MiB 对应三个张量大小，可对照工作集扫描判断缓存影响。", .53),
    ("host", "主机复制", "图下方左侧给出 64 MiB pinned 内存的 H2D 与 D2H。",
     "两个方向分别计时，使用有效载荷计算带宽。"),
    ("peer", "跨卡复制", "图下方右侧给出两卡之间的 256 MiB 框架复制。",
     "HCCS 可达来自拓扑查询。这里保留框架复制的双方向实测值。", .53),
)

CHIP_910C = (
    ("overview", "总览", "每个 910C 模组有两个计算 die，各有 24 AIC、48 AIV、L2 与 HBM。",
     "华为论文中的 CloudMatrix384 按 384 个双 die 封装计数。"),
    ("compute", "Die 内计算", "每个 die 的 24 AIC 运行矩阵核，48 AIV 运行向量核。",
     "AIC 和 AIV 有各自的 Scalar 与核内缓冲。完整流水见下方计算路径。"),
    ("memory", "Die 内存储", "每个 die 对应 192 MB L2 与 65,536 MiB HBM。",
     "核数和显存容量按单 die 表示，功耗记录按双 die 模组表示。"),
    ("sio", "模组内 SIO", "SIO 连通同模组的两个 die。",
     "原测单向 178 GB/s。256 MiB 框架复制复测的两个方向分别为 166.0 / 165.2 GB/s。", .36),
    ("switch", "跨模组 HCCS_SW", "跨模组可达关系经过 HCCS 交换机。",
     "原测单向 137 GB/s。256 MiB 框架复制复测的两个方向分别为 135.1 / 134.8 GB/s。", .52),
    ("host", "主机路径", "主机与 die 的复制带宽采用 pinned 内存测量。",
     "主机路径按逻辑端点绘制。"),
)

CORE_910C = (
    ("overview", "总览", "910C 每个 die 内的 Cube 和 Vector 分开调度，各有私有缓冲与 Scalar。",
     "图示采用 CANN 的典型 GM 数据通路。原图中的平台接口标注和实测细节可在下方展开。"),
    ("cube", "Cube 矩阵乘", "矩阵块由 MTE2 搬至 L1，经 MTE1 分别进入 L0A、L0B。",
     "Mmad 累加在 L0C，结果通过 FixPipe 搬出。复测 MatMulV2 与 QuantBatchMatmulV3 均报告 AI_CORE。"),
    ("vector", "Vector 运算", "MTE2 从 GM 搬入 UB，Vector 读写 UB，MTE3 搬回 GM。",
     "本机复测的 AXPY 报告 AI_VECTOR_CORE。", .5),
    ("mix", "Cube → Vector", "计算核之间的一种典型交接方式，是从 FixPipe 写入 GM 工作区，再由 AIV 搬入 UB。",
     "工作区可由本 die 的 L2 承接。"),
    ("control", "指令调度", "各核的 Scalar 各自取指、计算地址并将指令分发到对应队列。",
     "原实测逐一验证 EVENT_ID0–7。SetFlag / WaitFlag 表示跨流水依赖，PipeBarrier 约束同一流水。"),
)

MEMORY_910C = (
    ("overview", "总览", "片上 L1/L0/UB 由软件管理。L2 为 die 内共享缓存，HBM 对应该 die。",
     "右侧并列展示原测和复测采用的三种访存口径。"),
    ("buffers", "核内缓冲", "Cube 侧的 L1/L0 与 Vector 侧的 UB 属于各自的核。",
     "标量扫描 GM 工作集时，L1/L0/UB 不参与自动缓存。"),
    ("scalar", "标量延迟", "同一条标量依赖读微基准覆盖核内标量数据缓存、L2 与 HBM 工作集。",
     "128 B 随机环，预热后 3 次取最小。粗线到区间下限，细线到上限。", .53),
    ("mte", "GM → UB", "MTE2 从 GM 将一块数据显式搬进 UB。",
     "原测改变搬运块大小，复测固定 32 B 并改变地址跨度。两组结果分别报告。", .53),
    ("hbm", "HBM 带宽", "原测 48 核 MTE2 只读 1.56 TB/s，copy 1.28 TB/s。",
     "256 MiB 复测中，630.5 GB/s 按单份载荷计，约 1.26 TB/s 按读写字节合计。", .53),
    ("fabric", "片外互连", "主机 pinned 复制、同模组 SIO 和跨模组 HCCS_SW 各有实测数据。",
     "P2P 框架复制的物理通路与拓扑查询的可达关系采用各自的证据口径。"),
)


def flow_picker(figure_id, views):
    options = "\n".join(
        f'    <label><input type="radio" name="{figure_id}-path" value="{key}"'
        + (f' data-pan="{pan[0]}"' if pan else "")
        + f'{" checked" if key == "overview" else ""}><span>{escape(label)}</span></label>'
        for key, label, _, _, *pan in views
    )
    details = "\n".join(
        f'    <div data-path-detail="{key}"{" hidden" if key != "overview" else ""}>'
        f'<strong>{escape(summary)}</strong><p>{escape(detail)}</p></div>'
        for key, _, summary, detail, *_ in views
    )
    return f'''<fieldset class="ascend-path-picker" data-path-picker hidden>
    <legend>查看路径</legend>
    <div class="b910-path-options">
{options}
    </div>
  </fieldset>
  <div class="ascend-path-detail" aria-live="polite" aria-atomic="true">
{details}
  </div>
  <p class="ascend-path-hint">左右滚动查看完整路径。</p>'''


def figure(figure_id, svg, title, caption, filename, sources, views):
    citations = " · ".join(
        f'<a href="{escape(url, quote=True)}">{escape(name)}</a>' for name, url in sources
    )
    return f'''<figure class="fig" data-fit="1" data-path-explorer aria-labelledby="{figure_id}-cap">
  <figcaption class="fig-cap" id="{figure_id}-cap">
    <span class="fig-cap-t">{escape(title)}</span>
    <details class="ascend-figure-notes">
      <summary>图注与来源</summary>
      <span class="fig-cap-n">{escape(caption)}</span>
      <span class="fig-cap-n ascend-diagram-sources">{citations}</span>
    </details>
  </figcaption>
  {flow_picker(figure_id, views)}
  <div class="fig-plate" id="{figure_id}-art" style="--fw:1100" tabindex="0" role="region"
       aria-label="{escape(title)}，原尺寸模式下可横向滚动">
    {svg}
  </div>
  <div class="fig-foot" style="gap:14px">
    <a class="ascend-diagram-download" href="./{filename}" download>下载 SVG</a>
    <button class="fig-btn" type="button" aria-controls="{figure_id}-art" aria-pressed="false">1:1</button>
  </div>
</figure>'''


def specs_910b():
    # Public aggregate values shown in the page's measurement tables.
    latencies = [(1, 139.0), (16, 141.3), (64, 151.5), (256, 193.7), (512, 200.4)]
    copies = [(128, 613.2), (256, 613.0), (512, 626.2)]
    host = {"H2D": 21.5, "D2H": 19.2}
    peers = (20.82, 20.82)
    return [
        ("chip", "chip-architecture.svg", chip_diagram(host["H2D"], host["D2H"], peers[0]),
         "整卡逻辑结构与片外连接",
         "20 AIC + 40 AIV 为设备查询值。方格展示 1:2 的逻辑组成，顺序和位置仅为图示。",
         [("910B 论文图 3.1", SCAN), ("昇腾拓扑字段说明", TOPO), ("展开 AIC / AIV 流水", "#core")],
         CHIP_910B),
        ("core", "compute-paths.svg", compute_diagram("910B", 20, 40),
         "Cube 和 Vector 各自的计算与搬运流水",
         "数据通路参考 Atlas A2 文档和 910B 论文。缓冲容量取自 SDK，实例来自算子 Profile。",
         [("CANN A2 硬件结构与典型数据流", CANN), ("910B 论文图 3.1", SCAN),
          ("混合算子工作区", MIX), ("算子 profile", "#profile")], CORE_910B),
        ("memory", "memory-interconnect.svg", memory_diagram(latencies, copies, host, peers),
         "片上缓冲、共享 L2 与片外访问",
         "左侧是存储层次，右侧是依赖搬运与设备内复制实测，底部是主机和跨卡路径。",
         [("依赖搬运实测", "#deep-probes"), ("复制与互连实测", "#interconnect")],
         MEMORY_910B),
    ]


def specs_910c():
    return [
        ("m5-chip", "chip-architecture.svg", chip_910c(),
         "双 die 模组与节点互连",
         "核数、HBM 和 L2 按单 die 标注。实测复制、拓扑查询与论文标称采用各自的口径。",
         [("华为 CloudMatrix384 图 3", CLOUDMATRIX), ("Atlas A3 拓扑字段", A3_TOPO),
          ("本站复测", "#m5-retest")], CHIP_910C),
        ("m5-core", "compute-paths.svg", compute_diagram("910C", 24, 48),
         "Cube / Vector 计算、搬运和指令调度",
         "通路参考 CANN 和华为论文。另附缓冲容量、事件验证和算子 Profile 摘要。",
         [("CANN 典型数据流", CANN), ("华为 xDeepServe 图 2", XDEEPSERVE),
          ("本站复测与 profile", "#m5-retest")], CORE_910C),
        ("m5-memory", "memory-interconnect.svg", memory_910c(),
         "显式缓冲、共享 L2 与片外访问",
         "延迟区分标量随机环和 MTE 依赖搬运。原测与复测的工作集、总线和计量口径分别标注。",
         [("CANN 存储和搬运单元", CANN), ("Atlas A3 拓扑字段", A3_TOPO),
          ("访存实测摘要", "#m5-retest")], MEMORY_910C),
    ]


def render_page(directory, prefix, specs, *, retain_original=False):
    page_file = directory / "index.html"
    page = page_file.read_text(encoding="utf-8")
    for section, filename, svg, title, caption, sources, views in specs:
        start = page.index("<figure ", page.index(f'id="{section}"'))
        end = page.index("</figure>", start) + len("</figure>")
        old = page[start:end]
        new = figure(f"{prefix}-{section}", svg, title, caption, filename, sources, views)
        if retain_original and "data-path-explorer" not in old.split(">", 1)[0]:
            new += ('\n<details class="ascend-diagram-record">'
                    '<summary>原图与完整标注</summary>\n'
                    + old + "\n</details>\n")
        page = page[:start] + new + page[end:]
        (directory / filename).write_text(svg + "\n", encoding="utf-8")

    page = re.sub(
        r'<link rel="stylesheet" href="\./architecture-paths\.css\?[^"]+">\s*'
        r'<script defer src="\./architecture-paths\.js\?[^"]+"></script>\s*', "", page, count=1,
    )
    if 'href="../ascend-diagrams.css?' not in page:
        assets = ('<link rel="stylesheet" href="../ascend-diagrams.css?v=1">\n'
                  '<script defer src="../ascend-diagrams.js?v=1"></script>\n')
        page = page.replace("</head>", assets + "</head>", 1)
    page_file.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    hardware = Path(__file__).resolve().parents[1] / "public" / "hardware"
    b910 = hardware / "Ascend-910B"
    render_page(b910, "b910", specs_910b())
    render_page(hardware / "Ascend-910C", "c910", specs_910c(), retain_original=True)
