"""
UI 美化组件模块：奶油治愈风 — 统一页面头部、加载动画、卡片等组件。
"""

import streamlit as st
from contextlib import contextmanager

# ---- 模板常量，用占位符避免 f-string 中大括号冲突 ----

HEADER_TEMPLATE = """
<div style="
    background: linear-gradient(135deg, rgba(255,255,255,0.85) 0%, rgba(255,248,242,0.9) 100%);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(243, 213, 192, 0.5);
    border-top: 4px solid COLOR;
    padding: 28px 32px;
    border-radius: 20px;
    margin-bottom: 24px;
    text-align: center;
    position: relative;
    overflow: hidden;
    box-shadow: 0 6px 24px rgba(139, 111, 94, 0.1);
">
    <div style="position: absolute; top: -30px; right: -30px; width: 120px; height: 120px; background: radial-gradient(circle, rgba(232,168,124,0.15) 0%, transparent 70%); border-radius: 50%;"></div>
    <div style="position: absolute; bottom: -20px; left: -20px; width: 80px; height: 80px; background: radial-gradient(circle, rgba(212,165,116,0.12) 0%, transparent 70%); border-radius: 50%;"></div>
    <div style="font-size: 36px; margin-bottom: 10px; position: relative; z-index: 1;">ICON</div>
    <div style="font-size: 21px; font-weight: 700; color: #3D2B1F; margin-bottom: 8px; position: relative; z-index: 1; letter-spacing: 1px;">TITLE</div>
    <div style="display: inline-block; background: COLOR15; color: COLOR; padding: 3px 14px; border-radius: 999px; font-size: 12px; font-weight: 500; position: relative; z-index: 1; letter-spacing: 0.5px;">SUBTITLE</div>
</div>
"""

CARD_TEMPLATE = """
<div style="
    border: 1px solid #F3D5C0;
    border-left: 4px solid COLOR;
    border-radius: 14px;
    padding: 18px 22px;
    margin: 10px 0;
    background: linear-gradient(135deg, rgba(255,255,255,0.7), rgba(255,248,240,0.6));
    backdrop-filter: blur(6px);
    transition: all 0.3s ease;
    box-shadow: 0 2px 10px rgba(139, 111, 94, 0.04);
">
    <div style="font-weight: 700; font-size: 15px; margin-bottom: 10px; color: COLOR;">TITLE</div>
    <div style="font-size: 13px; color: #6B5344; line-height: 1.8;">CONTENT</div>
</div>
"""

LOADING_TEMPLATE = """
<div style="text-align: center; padding: 50px 20px;">
    <div style="display: inline-block; width: 64px; height: 64px; border: 3px solid #F3D5C0; border-top-color: #E8A87C; border-radius: 50%; animation: spin 1s linear infinite;"></div>
    <style>
        @keyframes spin {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(360deg); }} }}
    </style>
    <div style="font-size: 15px; color: #8B6F5E; margin-top: 18px; font-weight: 500;">MESSAGE</div>
    <div style="font-size: 12px; color: #B8A090; margin-top: 6px;">正在为你精心打磨中...</div>
</div>
"""


def render_header(icon: str, title: str, subtitle: str = ""):
    """渲染统一的页面头部 - 奶油治愈风"""
    color = "#E8A87C"
    html = HEADER_TEMPLATE
    html = html.replace("COLOR15", color + "15")
    html = html.replace("COLOR", color)
    html = html.replace("ICON", icon)
    html = html.replace("TITLE", title)
    html = html.replace("SUBTITLE", subtitle)
    st.markdown(html, unsafe_allow_html=True)


def render_card(title: str, content: str, color: str = "#E8A87C"):
    """渲染卡片组件 - 奶油治愈风"""
    html = CARD_TEMPLATE.replace("COLOR", color).replace("TITLE", title).replace("CONTENT", content)
    st.markdown(html, unsafe_allow_html=True)


@contextmanager
def show_loading(message: str = "AI 正在生成中..."):
    """带加载动画的上下文管理器 - 奶油治愈风"""
    placeholder = st.empty()
    with placeholder.container():
        html = LOADING_TEMPLATE.replace("MESSAGE", message)
        st.markdown(html, unsafe_allow_html=True)
    yield
    placeholder.empty()
