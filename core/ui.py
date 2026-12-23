# -*- coding: utf-8 -*-
"""统一视觉组件：配色、Plotly 样式、指标卡与状态横幅。"""
from html import escape

import plotly.graph_objects as go

# 靛紫极光渐变主题调色板（按固定顺序使用）
BLUE = "#6c5ce7"       # 主色：靛紫
ORANGE = "#ff7a6b"     # 点缀：珊瑚
AQUA = "#00c2a8"       # 青绿
YELLOW = "#f5a623"     # 琥珀
MAGENTA = "#e879b9"    # 品红
GREEN = "#10b981"      # 翠绿
VIOLET = "#8b5cf6"     # 亮紫
RED = "#ef4444"        # 警示红
PALETTE = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED]

INK = "#1e1b3a"        # 深靛墨色
MUTED = "#6b6880"      # 柔紫灰
GRID = "#eceaf5"
AXIS = "#cfcbe0"
SURFACE = "#ffffff"

# 靛紫单色顺序色阶（浅薰衣草 -> 深靛紫）
BLUE_RAMP = [
    "#f1edff", "#e6dfff", "#d8cdff", "#c7b6fc", "#b49df8", "#9f82f2", "#8a68ec", "#7555e4",
    "#6244d3", "#5236bf", "#432ba8", "#35218d", "#281970",
]
BLUE_SCALE = [[i / (len(BLUE_RAMP) - 1), c] for i, c in enumerate(BLUE_RAMP)]
# 热力图用较短色阶（浅 -> 中紫），保证深色文字在色块上可读；
# 必须重新归一化到 0–1，否则 plotly.js 会回退到默认红蓝色阶。
BLUE_SCALE_TEXT = [[p / BLUE_SCALE[7][0], c] for p, c in BLUE_SCALE[:8]]

STATUS_COLOR = {"good": "#10b981", "warning": "#f5a623", "critical": "#e5484d"}
STATUS_ICON = {"good": "✅", "warning": "⚠️", "critical": "⛔"}

PLOTLY_CONFIG = {"displayModeBar": False, "locale": "zh-CN"}


def style_fig(fig, height=360, show_legend=True, margin_top=40):
    """统一的图表外观：白底、细网格、弱化轴线。"""
    fig.update_layout(
        height=height,
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(
            family="system-ui, -apple-system, 'Segoe UI', 'Microsoft YaHei', sans-serif",
            color=INK,
            size=13,
        ),
        margin=dict(l=8, r=16, t=margin_top, b=8),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(color=MUTED, size=12),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor="#e7e7e7",
            font=dict(color=INK, size=12),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=AXIS,
        tickfont=dict(color=MUTED),
        title_font=dict(color=MUTED),
    )
    fig.update_yaxes(
        gridcolor=GRID,
        zeroline=False,
        linecolor=AXIS,
        tickfont=dict(color=MUTED),
        title_font=dict(color=MUTED),
    )
    return fig


def plot(st, fig, key=None):
    """兼容新旧 Streamlit 的 plotly 渲染。"""
    try:
        st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG, key=key)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG, key=key)


def stat_grid(items):
    """items: [(label, value, sub), ...] -> 指标卡 HTML。"""
    cells = []
    for label, value, sub in items:
        cells.append(
            f'<div class="stat-card"><div class="stat-label">{escape(str(label))}</div>'
            f'<div class="stat-value">{escape(str(value))}</div>'
            f'<div class="stat-sub">{escape(str(sub))}</div></div>'
        )
    return f'<div class="stat-grid">{"".join(cells)}</div>'


def section(st, title, desc=""):
    st.markdown(
        f'<div class="section-title">{escape(title)}</div>'
        + (f'<div class="section-desc">{escape(desc)}</div>' if desc else ""),
        unsafe_allow_html=True,
    )


def chart_note(st, text):
    st.markdown(f'<div class="chart-note">{escape(text)}</div>', unsafe_allow_html=True)


def result_banner(level, status, score, extra=""):
    icon = STATUS_ICON.get(status, "")
    color = STATUS_COLOR.get(status, MUTED)
    return (
        f'<div class="result-banner" style="border-left:6px solid {color};">'
        f'<div class="result-score" style="color:{color};">{score}<span>/100</span></div>'
        f'<div><div class="result-title">{icon} {escape(level)}</div>'
        f'<div class="result-sub">{escape(extra)}</div></div></div>'
    )
