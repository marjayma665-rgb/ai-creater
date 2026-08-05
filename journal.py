"""
创作日记系统模块：日历视图 + 碎片化输入 + AI 润色成文。
"""

import streamlit as st
from datetime import datetime, timedelta
import calendar
from ui_components import render_header, show_loading
from llm_service import llm_service

# ---- 初始化 ----
def _init_diary():
    if "diary_entries" not in st.session_state:
        st.session_state["diary_entries"] = {}   # {"2026-08-05": {...}}
    if "diary_selected_date" not in st.session_state:
        st.session_state["diary_selected_date"] = datetime.now().strftime("%Y-%m-%d")
    if "gen_history" not in st.session_state:
        st.session_state["gen_history"] = []

# ---- 兼容：内容生成自动存档（与日记分离）----
def auto_save_journal(entry_type: str, topic: str, content: str):
    _init_diary()
    st.session_state["gen_history"].insert(0, {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "type": entry_type,
        "topic": topic,
        "content": content[:200] + "..." if len(content) > 200 else content,
        "full_content": content,
    })


# ---- 月历（Streamlit 原生按钮网格，点击不触发浏览器导航）----
CAL_STYLE = """
<style>
.cal-btn button {
    min-height: 30px !important; font-size: 11px !important;
    border-radius: 8px !important; padding: 2px 1px !important;
    border: none !important; transition: all 0.2s !important;
    line-height: 1.2 !important;
}
.cal-btn-sel button { background: #4A3728 !important; color: #FFF !important; font-weight: 700 !important; }
.cal-btn-today button { background: #F3D5C0 !important; color: #5C4033 !important; font-weight: 700 !important; border: 1.5px dashed #E8A87C !important; }
.cal-btn-normal button { background: rgba(255,248,240,0.7) !important; color: #B8A090 !important; }
.cal-btn-normal button:hover { background: rgba(232,168,124,0.2) !important; }
</style>
"""

def _render_calendar(year: int, month: int, entries: dict, sel_date: str):
    """用 st.columns + st.button 渲染可点击月历"""
    cal = calendar.Calendar(firstweekday=6)
    month_days = cal.monthdayscalendar(year, month)
    mn = ["一月", "二月", "三月", "四月", "五月", "六月",
          "七月", "八月", "九月", "十月", "十一月", "十二月"]
    wd_cn = ["日", "一", "二", "三", "四", "五", "六"]

    today = datetime.now().strftime("%Y-%m-%d")
    gen_history = st.session_state.get("gen_history", [])
    gen_by_date = {}
    for rec in gen_history:
        ts = rec.get("timestamp", "")
        ds = ts[:10] if len(ts) >= 10 else ""
        if ds:
            gen_by_date[ds] = gen_by_date.get(ds, 0) + 1

    # 容器背景
    st.markdown("""
    <div style="
        background:linear-gradient(180deg,rgba(255,255,255,0.65) 0%,rgba(255,245,237,0.7) 100%);
        border:1px solid rgba(243,213,192,0.35);border-radius:14px;
        padding:10px 10px 6px;margin-bottom:4px;
        box-shadow:0 2px 12px rgba(139,111,94,0.04);
    ">
    """, unsafe_allow_html=True)
    st.markdown('<div style="text-align:center;font-size:14px;font-weight:700;color:#5C4033;margin-bottom:6px;letter-spacing:2px;">{} {}</div>'.format(mn[month-1], year), unsafe_allow_html=True)

    # 星期标题
    hcols = st.columns(7)
    for i, w in enumerate(wd_cn):
        with hcols[i]:
            st.markdown('<div style="text-align:center;font-size:9px;color:#B8A090;padding:1px 0;">{}</div>'.format(w), unsafe_allow_html=True)

    # 日期按钮网格
    for week in month_days:
        cols = st.columns(7)
        for i, day in enumerate(week):
            with cols[i]:
                if day == 0:
                    st.markdown('<div style="height:30px;"></div>', unsafe_allow_html=True)
                else:
                    d = "{}-{:02d}-{:02d}".format(year, month, day)
                    has_diary = d in entries
                    gen_count = gen_by_date.get(d, 0)
                    is_sel = (d == sel_date)
                    is_today = (d == today)

                    # 构建标记文字
                    markers = []
                    if has_diary and not is_sel:
                        markers.append("📝")
                    if gen_count > 0 and not is_sel:
                        markers.append("·" if gen_count == 1 else "+{}".format(gen_count))
                    label = str(day) + (" " + "".join(markers) if markers else "")

                    # 按钮样式 class
                    if is_sel:
                        btn_class = "cal-btn cal-btn-sel"
                        btn_type = "primary"
                    elif is_today:
                        btn_class = "cal-btn cal-btn-today"
                        btn_type = "secondary"
                    else:
                        btn_class = "cal-btn cal-btn-normal"
                        btn_type = "secondary"

                    st.markdown('<div class="{}">'.format(btn_class), unsafe_allow_html=True)
                    if st.button(label, key="jcal_{}".format(d), type=btn_type, use_container_width=True):
                        st.session_state["diary_selected_date"] = d
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


# ---- 日记卡片 ----
DIARY_CARD = """
<div style="
    background:linear-gradient(135deg,rgba(255,255,255,0.8) 0%,rgba(255,248,242,0.7) 100%);
    backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
    border:1px solid rgba(243,213,192,0.4);
    border-radius:18px;padding:24px 26px;margin-bottom:16px;
    box-shadow:0 4px 18px rgba(139,111,94,0.06);
    position:relative;overflow:hidden;
">
    <div style="position:absolute;right:16px;top:16px;font-size:40px;opacity:0.06;">ICON</div>
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px;">
        <div style="width:46px;height:46px;border-radius:14px;background:linear-gradient(135deg,COLOR22,COLOR10);display:flex;align-items:center;justify-content:center;font-size:26px;">ICON</div>
        <div>
            <div style="font-size:15px;font-weight:700;color:#5C4033;">DATE</div>
            <div style="font-size:12px;color:#B8A090;">MOOD</div>
        </div>
    </div>
    <div style="font-size:14px;color:#5C4033;line-height:2;white-space:pre-wrap;">CONTENT</div>
</div>
"""


# ---- 主页面 ----
def journal_page():
    _init_diary()
    render_header("📖", "创作日记", "记录每一天的创作心情、困惑与成长")

    entries = st.session_state["diary_entries"]

    # ======== 渲染日历样式 ========
    st.markdown(CAL_STYLE, unsafe_allow_html=True)

    # ======== 月历 + 日期选择 ========
    now = datetime.now()
    view_year = st.session_state.get("journal_view_year", now.year)
    view_month = st.session_state.get("journal_view_month", now.month)

    col_cal, col_pick = st.columns([3, 1])
    with col_cal:
        _render_calendar(view_year, view_month, entries,
                         st.session_state["diary_selected_date"])
    # 月份切换按钮
    c_prev, c_today, c_next = st.columns([1, 2, 1])
    with c_prev:
        if st.button("◀ 上月", key="diary_prev_month", use_container_width=True):
            if view_month == 1:
                st.session_state["journal_view_month"] = 12
                st.session_state["journal_view_year"] = view_year - 1
            else:
                st.session_state["journal_view_month"] = view_month - 1
            st.rerun()
    with c_today:
        if st.button("📍 今天", key="diary_today_btn", use_container_width=True):
            st.session_state["journal_view_year"] = now.year
            st.session_state["journal_view_month"] = now.month
            st.session_state["diary_selected_date"] = now.strftime("%Y-%m-%d")
            st.rerun()
    with c_next:
        if st.button("下月 ▶", key="diary_next_month", use_container_width=True):
            if view_month == 12:
                st.session_state["journal_view_month"] = 1
                st.session_state["journal_view_year"] = view_year + 1
            else:
                st.session_state["journal_view_month"] = view_month + 1
            st.rerun()
    with col_pick:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="
            background:linear-gradient(180deg,rgba(255,255,255,0.6) 0%,rgba(255,248,240,0.65) 100%);
            border:1px solid rgba(243,213,192,0.35);border-radius:14px;
            padding:14px 16px;text-align:center;
        ">
            <div style="font-size:11px;color:#B8A090;margin-bottom:4px;">📅 当前日期</div>
            <div style="font-size:16px;font-weight:700;color:#5C4033;">{}</div>
        </div>
        """.format(st.session_state["diary_selected_date"]), unsafe_allow_html=True)

    st.markdown("---")
    sel = st.session_state["diary_selected_date"]
    today_str = now.strftime("%Y-%m-%d")

    # ======== 非今天日期：只读模式（未来日期也显示未找到）=======
    if sel != today_str:
        if sel > today_str:
            st.info("📭 **未找到内容** — {} 还没有创作日记记录".format(sel))
            return
        if sel in entries:
            # 已有日记 → 只读展示
            e = entries[sel]
            mood_map = {"😢":"🌧️","😤":"⚡","😐":"☁️","😌":"🌿","😊":"🌸","🥳":"🎉"}
            icon = mood_map.get(e.get("mood_emoji",""), "✨")
            color = "#E8A87C"
            html = DIARY_CARD
            html = html.replace("COLOR22", color + "22").replace("COLOR10", color + "10")
            html = html.replace("COLOR", color).replace("ICON", icon)
            html = html.replace("DATE", sel)
            html = html.replace("MOOD", e.get("mood_emoji","") + " " + e.get("mood_label",""))
            html = html.replace("CONTENT", e.get("composed",""))
            st.markdown(html, unsafe_allow_html=True)
            with st.expander("📝 查看原始记录碎片"):
                f = e.get("fragments", {})
                for k, label in [("created","今日创作"), ("problems","遇到问题"),
                                 ("feedback","收获反馈"), ("inspiration","灵感碎片")]:
                    st.caption("**{}**".format(label))
                    st.write(f.get(k, "(未填写)"))
            st.caption("⏳ 非当日日记仅支持查看，如需编辑请切换到今日日期。")
            # 非今天的 AI 创作回顾
            st.markdown("---")
            _render_today_generation_summary(sel)
        else:
            # 无日记 → "未找到内容"
            st.info("📭 **未找到内容** — {} 还没有创作日记记录".format(sel))
        return

    # ======== 今天日期：正常写日记 / 已有日记展示 ========
    if sel in entries:
        e = entries[sel]
        mood_map = {"😢":"🌧️","😤":"⚡","😐":"☁️","😌":"🌿","😊":"🌸","🥳":"🎉"}
        icon = mood_map.get(e.get("mood_emoji",""), "✨")
        color = "#E8A87C"
        html = DIARY_CARD
        html = html.replace("COLOR22", color + "22").replace("COLOR10", color + "10")
        html = html.replace("COLOR", color).replace("ICON", icon)
        html = html.replace("DATE", sel)
        html = html.replace("MOOD", e.get("mood_emoji","") + " " + e.get("mood_label",""))
        html = html.replace("CONTENT", e.get("composed",""))
        st.markdown(html, unsafe_allow_html=True)

        with st.expander("📝 查看原始记录碎片"):
            f = e.get("fragments", {})
            for k, label in [("created","今日创作"), ("problems","遇到问题"),
                             ("feedback","收获反馈"), ("inspiration","灵感碎片")]:
                st.caption("**{}**".format(label))
                st.write(f.get(k, "(未填写)"))

        col_r, _ = st.columns([1, 3])
        with col_r:
            if st.button("✏️ 重写这一天", key="rw_{}".format(sel)):
                del st.session_state["diary_entries"][sel]
                st.rerun()
        return

    # ======== 新日记 → 表单 ========
    st.markdown("### ✍️ {} 的创作日记".format(sel))

    mood = st.select_slider(
        "😊 今天的心情",
        options=["😢 低落", "😤 烦躁", "😐 平静", "😌 满足", "😊 开心", "🥳 超棒"],
        value="😌 满足",
    )

    created = st.text_area("今天创作了什么？", height=80, key="d_created",
        placeholder="如：拍了一期通勤穿搭视频 / 写了3篇小红书文案 / 剪辑了一个vlog...")

    problems = st.text_area("遇到了什么问题？", height=80, key="d_problems",
        placeholder="如：拍摄光线不好 / 剪辑节奏把握不准 / 选题纠结了很久...")

    feedback = st.text_area("收获了什么反馈或心得？", height=80, key="d_feedback",
        placeholder="如：粉丝说这期很实用 / 发现中午发布流量更好...")

    inspiration = st.text_area("有什么灵感碎片？", height=80, key="d_inspiration",
        placeholder="如：想尝试旧衣改造系列 / 出一个5分钟化妆挑战...")

    if st.button("✨ AI 帮我写成日记", type="primary", use_container_width=True):
        if not any(x.strip() for x in [created, problems, feedback, inspiration]):
            st.warning("至少填写一个碎片内容哦~")
            return

        with show_loading("AI 正在把你的碎碎念变成一篇温暖的日记..."):
            mood_emoji = mood.split(" ")[0]
            mood_label = mood.split(" ")[1] if len(mood.split(" ")) > 1 else ""
            composed = llm_service.compose_diary(
                mood=mood,
                created=created.strip() or "今天没有特别创作什么",
                problems=problems.strip() or "没有遇到特别的问题",
                feedback=feedback.strip() or "暂无反馈",
                inspiration=inspiration.strip() or "暂无新灵感",
            )

        entries[sel] = {
            "mood_emoji": mood_emoji,
            "mood_label": mood_label,
            "fragments": {"created": created, "problems": problems,
                          "feedback": feedback, "inspiration": inspiration},
            "composed": composed,
        }
        st.rerun()

    # ======== 今日AI创作回顾 ========
    st.markdown("---")
    _render_today_generation_summary(sel)


# ---- 今日AI创作回顾组件 ----
TYPE_ICONS = {
    "账号创意企划书": "📋",
    "单篇内容": "✍️",
    "视觉配图创意": "🎨",
}

def _render_today_generation_summary(date_str: str):
    """在日记页面底部展示当天AI生成记录"""
    gen_history = st.session_state.get("gen_history", [])
    today_recs = [r for r in gen_history if r.get("timestamp", "")[:10] == date_str]

    if not today_recs:
        st.markdown("""
        <div style="
            text-align:center;padding:20px;opacity:0.5;
            font-size:12px;color:#B8A090;
        ">
            这一天还没有 AI 生成记录
        </div>
        """, unsafe_allow_html=True)
        return

    st.markdown("""
    <div style="
        display:flex;align-items:center;gap:8px;margin-bottom:12px;
        font-size:14px;font-weight:700;color:#5C4033;
    ">
        <span>🤖</span> 今日AI创意生成回顾
        <span style="
            font-size:11px;font-weight:400;color:#B8A090;
            background:rgba(243,213,192,0.3);padding:2px 10px;border-radius:999px;
        ">共 {} 条</span>
    </div>
    """.format(len(today_recs)), unsafe_allow_html=True)

    for rec in today_recs:
        rec_type = rec.get("type", "未知")
        icon = TYPE_ICONS.get(rec_type, "📌")
        time_str = rec.get("timestamp", "")[11:16] if len(rec.get("timestamp", "")) >= 16 else ""
        topic = rec.get("topic", "")
        preview = rec.get("content", "")

        card_html = """
        <div style="
            background:linear-gradient(135deg,rgba(255,255,255,0.6) 0%,rgba(255,248,242,0.55) 100%);
            backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);
            border:1px solid rgba(243,213,192,0.3);
            border-left:3px solid #E8A87C;
            border-radius:12px;padding:14px 16px;margin-bottom:10px;
        ">
            <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
                <span style="font-size:18px;">ICON</span>
                <span style="font-size:13px;font-weight:700;color:#5C4033;">TYPE</span>
                <span style="font-size:11px;color:#C9A88C;">TOPIC</span>
                <span style="margin-left:auto;font-size:10px;color:#B8A090;background:rgba(243,213,192,0.25);padding:2px 8px;border-radius:999px;">TIME</span>
            </div>
            <div style="font-size:12px;color:#6B5344;line-height:1.6;">PREVIEW</div>
        </div>
        """
        card_html = card_html.replace("ICON", icon)
        card_html = card_html.replace("TYPE", rec_type)
        card_html = card_html.replace("TOPIC", topic)
        card_html = card_html.replace("TIME", time_str)
        card_html = card_html.replace("PREVIEW", preview[:150] + ("..." if len(preview) > 150 else ""))
        st.markdown(card_html, unsafe_allow_html=True)

        with st.expander("📄 展开查看完整内容"):
            full = rec.get("full_content", rec.get("content", ""))
            st.markdown(full)
