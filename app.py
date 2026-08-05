"""
AI 创意企划师 — 主入口文件
自媒体可视化创意企划 & 高颜值创作日记平台
"""

import streamlit as st
from config import Config
from utils import init_session_state
from creative_plan import creative_plan_page
from content_gen import content_gen_page
from visual_plan import visual_plan_page
from journal import journal_page, auto_save_journal
from record import record_page


# ============================================================
# 页面配置
# ============================================================
st.set_page_config(
    page_title=Config.APP_TITLE,
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# 自定义 CSS 样式 - 奶油治愈风
# ============================================================
st.markdown("""
<style>
    /* ---------- 动画关键帧 ---------- */
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        25% { transform: translateY(-12px) rotate(2deg); }
        50% { transform: translateY(-6px) rotate(-1deg); }
        75% { transform: translateY(-18px) rotate(1deg); }
    }
    @keyframes floatSlow {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    @keyframes floatX {
        0%, 100% { transform: translateX(0px); }
        50% { transform: translateX(15px); }
    }
    @keyframes shimmer {
        0% { background-position: -200% center; }
        100% { background-position: 200% center; }
    }
    @keyframes fadeInUp {
        0% { opacity: 0; transform: translateY(30px); }
        100% { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeIn {
        0% { opacity: 0; }
        100% { opacity: 1; }
    }
    @keyframes pulseSoft {
        0%, 100% { box-shadow: 0 0 0 0 rgba(232, 168, 124, 0.35); }
        50% { box-shadow: 0 0 0 18px rgba(232, 168, 124, 0); }
    }
    @keyframes rotateSlow {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    @keyframes bgShift {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    @keyframes cardHover {
        0% { transform: translateY(0); box-shadow: 0 4px 20px rgba(0,0,0,0.04); }
        100% { transform: translateY(-6px); box-shadow: 0 16px 40px rgba(232,168,124,0.15); }
    }

    /* ---------- 全局 ---------- */
    .stApp {
        background: #FFF5ED;
        background-image:
            radial-gradient(ellipse 600px 400px at 10% 20%, rgba(243, 213, 192, 0.35) 0%, transparent 70%),
            radial-gradient(ellipse 500px 500px at 85% 75%, rgba(232, 168, 124, 0.15) 0%, transparent 70%),
            radial-gradient(ellipse 400px 300px at 50% 50%, rgba(255, 240, 225, 0.5) 0%, transparent 70%);
        background-size: 200% 200%;
        animation: bgShift 20s ease-in-out infinite;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    }

    /* ---------- 侧边栏 - 奶油暖调 ---------- */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #5C4033 0%, #7B5B47 40%, #8B6F5E 100%);
        color: #FFF5ED;
    }
    [data-testid="stSidebar"] .stMarkdown {
        color: #F3D5C0;
    }
    [data-testid="stSidebar"] hr {
        border-color: rgba(243, 213, 192, 0.2);
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] > div {
        gap: 6px;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: rgba(255,245,237,0.06);
        border-radius: 12px;
        padding: 10px 14px !important;
        transition: all 0.3s ease;
        border: 1px solid transparent;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(255,245,237,0.14);
        border-color: rgba(243,213,192,0.2);
        transform: translateX(4px);
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label[data-selected="true"] {
        background: linear-gradient(135deg, rgba(232,168,124,0.35), rgba(212,165,116,0.3));
        border-color: rgba(232,168,124,0.5);
        font-weight: 600;
    }

    /* ---------- 滚动条 ---------- */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #FFF5ED; }
    ::-webkit-scrollbar-thumb {
        background: #D4A574;
        border-radius: 3px;
    }

    /* ---------- 主按钮 - 奶油感 ---------- */
    .stButton > button {
        background: linear-gradient(135deg, #E8A87C 0%, #D4A574 50%, #C9976A 100%) !important;
        background-size: 200% auto !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 999px !important;
        padding: 12px 32px !important;
        font-weight: 600 !important;
        letter-spacing: 0.5px !important;
        transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1.2) !important;
        box-shadow: 0 4px 15px rgba(232, 168, 124, 0.3) !important;
    }
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.02) !important;
        box-shadow: 0 12px 30px rgba(232, 168, 124, 0.45) !important;
        background-position: right center !important;
    }
    .stButton > button:active {
        transform: translateY(-1px) scale(0.98) !important;
    }

    /* ---------- 输入框 ---------- */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        border-radius: 14px !important;
        border: 1.5px solid #8B6F5E !important;
        background: #4A3728 !important;
        color: #FFF5ED !important;
        caret-color: #E8A87C !important;
        transition: all 0.3s ease !important;
        padding: 10px 16px !important;
    }
    .stTextInput > div > div > input::placeholder,
    .stTextArea > div > div > textarea::placeholder {
        color: #A0806A !important;
        opacity: 1 !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #E8A87C !important;
        box-shadow: 0 0 0 3px rgba(232, 168, 124, 0.25) !important;
        background: #5C4033 !important;
        color: #FFFFFF !important;
    }

    /* ---------- SelectBox ---------- */
    .stSelectbox > div > div {
        border-radius: 14px !important;
        border: 1.5px solid #8B6F5E !important;
        background: #4A3728 !important;
    }
    .stSelectbox > div > div > div {
        color: #FFF5ED !important;
    }
    .stSelectbox [data-baseweb="select"] svg {
        fill: #E8A87C !important;
    }
    /* 下拉选项面板 */
    [data-baseweb="popover"] {
        background: #4A3728 !important;
        border: 1px solid #8B6F5E !important;
        border-radius: 12px !important;
    }
    [data-baseweb="popover"] li {
        color: #FFF5ED !important;
        background: #4A3728 !important;
    }
    [data-baseweb="popover"] li:hover {
        background: #5C4033 !important;
        color: #FFFFFF !important;
    }
    [data-baseweb="popover"] li[aria-selected="true"] {
        background: #6B4F3E !important;
        color: #E8A87C !important;
    }

    /* ---------- Slider ---------- */
    .stSlider [data-baseweb="slider"] [data-testid="stThumbValue"] {
        background: #4A3728 !important;
        color: #FFF5ED !important;
    }

    /* ---------- 全局文字颜色 - 强制深色确保可读性 ---------- */
    h1, h2, h3, h4, h5, h6 {
        color: #3D2B1F !important;
        font-weight: 700 !important;
    }
    p, .stMarkdown, span {
        color: #5C4033 !important;
    }
    /* selectbox / textinput / textarea 的 label */
    .stSelectbox label,
    .stTextInput label,
    .stTextArea label,
    .stSlider label,
    .stNumberInput label {
        color: #4A3728 !important;
        font-weight: 600 !important;
        font-size: 14px !important;
    }
    /* 展开器标题 */
    [data-testid="stExpander"] summary {
        color: #4A3728 !important;
        font-weight: 600 !important;
    }
    /* 单选框/复选框标签 */
    .stRadio label span,
    .stCheckbox label span {
        color: #5C4033 !important;
    }
    /* 信息框文字 */
    .stAlert p {
        color: #4A3728 !important;
    }

    /* ---------- 链接/文本 ---------- */
    a { color: #C9976A !important; }
    a:hover { color: #E8A87C !important; }

    /* ---------- 主区域容器留白 ---------- */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* ---------- 隐藏默认菜单 ---------- */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    /* ---------- 首页核心功能卡片按钮 ---------- */
    div[data-testid="stVerticalBlock"] div[data-testid="stButton"] button {
        background: linear-gradient(180deg, rgba(255,255,255,0.7) 0%, rgba(255,248,240,0.85) 100%) !important;
        border: 1px solid rgba(255,255,255,0.8) !important;
        border-radius: 22px !important;
        padding: 28px 16px 22px 16px !important;
        min-height: 200px !important;
        white-space: pre-line !important;
        line-height: 1.7 !important;
        color: #5C4033 !important;
        box-shadow: 0 4px 20px rgba(139,111,94,0.06) !important;
        transition: all 0.3s ease !important;
    }
    div[data-testid="stVerticalBlock"] div[data-testid="stButton"] button:hover {
        transform: translateY(-6px) !important;
        box-shadow: 0 16px 40px rgba(232,168,124,0.18) !important;
        border-color: rgba(232,168,124,0.5) !important;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 侧边栏导航 - 奶油暖调
# ============================================================
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 24px 0 12px 0;">
        <div style="
            width: 64px; height: 64px;
            margin: 0 auto 14px auto;
            background: linear-gradient(135deg, rgba(243,213,192,0.3), rgba(232,168,124,0.25));
            border-radius: 20px;
            display: flex; align-items: center; justify-content: center;
            font-size: 32px;
            animation: float 5s ease-in-out infinite;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(243,213,192,0.2);
        ">✨</div>
        <div style="font-size: 19px; font-weight: 700; color: #FFF5ED; letter-spacing: 1px;">
            AI 创意企划师
        </div>
        <div style="font-size: 11px; color: #C9A88C; margin-top: 6px; letter-spacing: 0.5px;">
            自媒体可视化创意企划平台
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # 支持 session_state 导航跳转
    nav_default = st.session_state.get("nav_page", "🏠 首页")
    pages = ["🏠 首页", "📋 账号创意企划书", "✍️ 单篇内容生成",
             "🎨 视觉配图创意", "📖 创作日记", "📊 创作记录"]
    page = st.radio(
        "📌 功能导航",
        pages,
        label_visibility="collapsed",
        index=pages.index(nav_default) if nav_default in pages else 0,
    )
    if "nav_page" in st.session_state:
        del st.session_state["nav_page"]

    st.markdown("---")
    st.markdown("""
    <div style="font-size: 10px; opacity: 0.45; text-align: center; letter-spacing: 0.5px;">
        V1.0 · 奶油治愈版<br>
        所有AI方案仅供思路参考
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# 初始化
# ============================================================
init_session_state()


# ============================================================
# 路由：根据导航显示不同页面
# ============================================================
if page == "🏠 首页":

    # ============ Hero 区域 ============
    hero_html = """
    <div style="position: relative; text-align: center; padding: 20px 20px 50px 20px; overflow: hidden;">
        <div style="position: absolute; top: 5%; left: 8%; font-size: 48px; opacity: 0.25; animation: float 7s ease-in-out infinite;">☁️</div>
        <div style="position: absolute; top: 12%; right: 10%; font-size: 36px; opacity: 0.2; animation: float 6.5s ease-in-out 1s infinite;">🌸</div>
        <div style="position: absolute; top: 50%; left: 5%; font-size: 28px; opacity: 0.18; animation: float 8s ease-in-out 0.5s infinite;">🌿</div>
        <div style="position: absolute; top: 40%; right: 6%; font-size: 44px; opacity: 0.2; animation: float 7.5s ease-in-out 1.8s infinite;">🕊️</div>
        <div style="position: absolute; bottom: 15%; left: 15%; font-size: 22px; opacity: 0.15; animation: floatSlow 5s ease-in-out 2s infinite;">⭐</div>
        <div style="position: absolute; bottom: 20%; right: 18%; font-size: 30px; opacity: 0.14; animation: floatSlow 6s ease-in-out 0.8s infinite;">💫</div>
        <div style="display: inline-block; background: rgba(255, 255, 255, 0.45); backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px); border: 1px solid rgba(255,255,255,0.6); border-radius: 28px; padding: 12px 28px; margin-bottom: 24px; animation: fadeIn 1s ease-out;">
            <span style="font-size: 15px; color: #8B6F5E; letter-spacing: 3px; font-weight: 500;">✦  WELCOME TO  ✦</span>
        </div>
        <div style="font-size: 44px; font-weight: 800; background: linear-gradient(135deg, #C9976A 0%, #E8A87C 35%, #D4A574 65%, #B8864E 100%); background-size: 200% auto; -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; margin: 16px 0 14px 0; letter-spacing: 3px; animation: shimmer 4s linear infinite;">AI 创意企划师</div>
        <div style="font-size: 17px; color: #A0806A; margin-bottom: 8px; line-height: 2; font-weight: 400; animation: fadeInUp 1s ease-out 0.2s both;">
            AI 帮你生成<span style="color:#C9976A;font-weight:600;">不撞款</span>、<span style="color:#C9976A;font-weight:600;">有故事</span>、<span style="color:#C9976A;font-weight:600;">高颜值</span>的自媒体全套创意企划
        </div>
        <div style="font-size: 14px; color: #B8A090; margin-bottom: 8px; animation: fadeInUp 1s ease-out 0.35s both;">
            自动记录你的创作成长日志，让每一份灵感都有迹可循
        </div>
    </div>
    """
    st.markdown(hero_html, unsafe_allow_html=True)

    # ============ 快捷入口按钮 ============
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🚀 立即创建企划书", use_container_width=True, key="hero_cta"):
            st.session_state["nav_page"] = "📋 账号创意企划书"
            st.rerun()
    with col_b:
        if st.button("✍️ 快速生成内容", use_container_width=True, key="hero_cta2"):
            st.session_state["nav_page"] = "✍️ 单篇内容生成"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ============ 核心功能卡片 ============
    st.markdown("""
    <div style="text-align: center; margin: 24px 0 20px 0;">
        <span style="
            font-size: 13px; color: #B8A090; letter-spacing: 4px;
            background: rgba(255,255,255,0.5);
            backdrop-filter: blur(10px);
            border-radius: 999px;
            padding: 8px 24px;
        ">核 心 功 能</span>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    cards = [
        ("📋", "账号创意企划书", "差异化人设定位\n完整内容矩阵 + 7天选题包", "#E8A87C", "📋 账号创意企划书"),
        ("✍️", "单篇内容生成", "原创情绪型文案\n爆款钩子 + 双平台适配", "#D4A574", "✍️ 单篇内容生成"),
        ("🎨", "视觉配图创意", "画面创意方案\n风格关键词 + 构图指引", "#C9976A", "🎨 视觉配图创意"),
        ("📖", "创作日记系统", "日历式贴心记录\nAI润色日记 + 成长复盘", "#B8864E", "📖 创作日记"),
    ]
    for col, (icon, title, desc, color, route) in zip([col1, col2, col3, col4], cards):
        with col:
            if st.button(
                "{}\n\n**{}**\n\n{}".format(icon, title, desc),
                key="card_{}".format(title),
                use_container_width=True,
            ):
                st.session_state["nav_page"] = route
                st.rerun()

    # ============ 数据统计区 ============
    st.markdown("<br>", unsafe_allow_html=True)
    total_entries = len(st.session_state.get("journal_entries", []))
    today_remaining = 5 - st.session_state.get("daily_count", 0)

    s1, s2, s3, s4 = st.columns(4)
    stats = [
        ("📝", f"{total_entries}", "创作记录"),
        ("🎯", f"{today_remaining}", "今日剩余次数"),
        ("💡", "4", "核心功能"),
        ("🌟", "治愈", "设计风格"),
    ]
    for s, (icon, num, label) in zip([s1, s2, s3, s4], stats):
        with s:
            stat_html = """
            <div style="
                text-align: center;
                padding: 18px 12px;
                background: rgba(255,255,255,0.4);
                backdrop-filter: blur(8px);
                border-radius: 16px;
                border: 1px solid rgba(243,213,192,0.3);
            ">
                <div style="font-size: 22px; margin-bottom: 4px;">ICON</div>
                <div style="font-size: 26px; font-weight: 800; color: #8B6F5E;">NUM</div>
                <div style="font-size: 11px; color: #B8A090; margin-top: 4px;">LABEL</div>
            </div>
            """
            stat_html = stat_html.replace("ICON", icon).replace("NUM", str(num)).replace("LABEL", label)
            st.markdown(stat_html, unsafe_allow_html=True)

    # ============ 工作流程区 ============
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin: 30px 0 24px 0;">
        <span style="
            font-size: 13px; color: #B8A090; letter-spacing: 4px;
            background: rgba(255,255,255,0.5);
            backdrop-filter: blur(10px);
            border-radius: 999px;
            padding: 8px 24px;
        ">创 作 流 程</span>
    </div>
    """, unsafe_allow_html=True)

    w1, w2, w3, w4 = st.columns(4)
    workflow_steps = [
        ("💭", "输入灵感", "填写赛道与风格偏好"),
        ("🤖", "AI 生成", "智能产出创意方案"),
        ("🎨", "配图企划", "获取视觉创意指引"),
        ("📖", "沉淀复盘", "每日创作日记记录"),
    ]
    for w, (icon, title, desc) in zip([w1, w2, w3, w4], workflow_steps):
        with w:
            step_html = """
            <div style="text-align: center; padding: 20px 14px;">
                <div style="
                    width: 56px; height: 56px;
                    margin: 0 auto 12px auto;
                    background: linear-gradient(135deg, #FFF5ED, #F3D5C0);
                    border-radius: 50%;
                    display: flex; align-items: center; justify-content: center;
                    font-size: 26px;
                    box-shadow: 0 4px 15px rgba(243,213,192,0.3);
                ">ICON</div>
                <div style="font-weight: 700; font-size: 14px; color: #5C4033; margin-bottom: 4px;">TITLE</div>
                <div style="font-size: 11px; color: #A0806A;">DESC</div>
            </div>
            """
            step_html = step_html.replace("ICON", icon).replace("TITLE", title).replace("DESC", desc)
            st.markdown(step_html, unsafe_allow_html=True)

    # ============ 每日灵感卡片区 ============
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(255,255,255,0.6), rgba(255,248,240,0.7));
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(243,213,192,0.3);
        border-radius: 20px;
        padding: 28px 32px;
        margin-top: 10px;
        position: relative;
        overflow: hidden;
    ">
        <div style="
            position: absolute; top: -30px; right: -20px;
            font-size: 100px; opacity: 0.06;
        ">🌸</div>
        <div style="
            font-size: 16px; font-weight: 700; color: #5C4033;
            margin-bottom: 10px;
            display: flex; align-items: center; gap: 8px;
        ">
            <span style="font-size: 20px;">💡</span> 每日创作灵感
        </div>
        <div style="
            font-size: 20px; font-weight: 600;
            color: #C9976A;
            line-height: 1.8;
            font-style: italic;
            quotes: "\\201C" "\\201D";
        ">
            &ldquo; 好的内容不是做出来的，<br>
            &nbsp;&nbsp;&nbsp;&nbsp;是你真正相信、用心感受后<br>
            &nbsp;&nbsp;&nbsp;&nbsp;自然流淌出来的光芒。 &rdquo;
        </div>
        <div style="
            margin-top: 14px; font-size: 12px; color: #B8A090;
        ">
            —— 用 AI 放大你的独特，而不是替代你
        </div>
    </div>
    """, unsafe_allow_html=True)

elif page == "📋 账号创意企划书":
    creative_plan_page()
    # 生成完成后自动保存日志
    if "last_plan" in st.session_state:
        entry = st.session_state.pop("last_plan")
        auto_save_journal(entry["type"], entry["field"], entry["content"])

elif page == "✍️ 单篇内容生成":
    content_gen_page()
    if "last_content" in st.session_state:
        entry = st.session_state.pop("last_content")
        auto_save_journal(entry["type"], entry["topic"], entry["content"])

elif page == "🎨 视觉配图创意":
    visual_plan_page()
    if "last_visual" in st.session_state:
        entry = st.session_state.pop("last_visual")
        auto_save_journal(entry["type"], entry["topic"], entry["content"])

elif page == "📖 创作日记":
    journal_page()

elif page == "📊 创作记录":
    record_page()
