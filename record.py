"""
创作记录模块：完整创作历史档案，日历视图 + 按日期分组展示所有AI生成内容。
"""
import streamlit as st
from datetime import datetime, timedelta
import calendar
from ui_components import render_header

# ---- 颜色常量 ----
CLR_PRIMARY = "#E8A87C"
CLR_DARK = "#5C4033"
CLR_LIGHT = "#FFF5ED"
CLR_BG = "#4A3728"

# ---- 分类图标/颜色 ----
TYPE_META = {
    "账号创意企划书": {"icon": "📋", "color": "#E8A87C", "gradient": "linear-gradient(135deg, #E8A87C22, #E8A87C10)"},
    "单篇内容":       {"icon": "✍️", "color": "#D4A574", "gradient": "linear-gradient(135deg, #D4A57422, #D4A57410)"},
    "视觉配图创意":    {"icon": "🎨", "color": "#C9976A", "gradient": "linear-gradient(135deg, #C9976A22, #C9976A10)"},
}


def _get_records_by_date():
    """将 gen_history 按日期分组，返回 {date_str: [record, ...]}"""
    history = st.session_state.get("gen_history", [])
    grouped = {}
    for rec in history:
        ts = rec.get("timestamp", "")
        # timestamp 格式 "2026-08-05 14:30"
        date_str = ts[:10] if len(ts) >= 10 else "未知日期"
        if date_str not in grouped:
            grouped[date_str] = []
        grouped[date_str].append(rec)
    return grouped


# ---- 月历（Streamlit 原生按钮网格）----
CAL_STYLE = """
<style>
.rcal-btn button {
    min-height: 30px !important; font-size: 11px !important;
    border-radius: 8px !important; padding: 2px 1px !important;
    border: none !important; transition: all 0.2s !important;
    line-height: 1.2 !important;
}
.rcal-btn-sel button { background: #4A3728 !important; color: #FFF !important; font-weight: 700 !important; }
.rcal-btn-today button { background: #F3D5C0 !important; color: #5C4033 !important; font-weight: 700 !important; border: 1.5px dashed #E8A87C !important; }
.rcal-btn-normal button { background: rgba(255,248,240,0.7) !important; color: #B8A090 !important; }
.rcal-btn-normal button:hover { background: rgba(232,168,124,0.2) !important; }
</style>
"""

def _render_calendar(year, month, records_by_date, sel_date):
    """用 st.columns + st.button 渲染可点击月历"""
    cal = calendar.Calendar(firstweekday=6)
    month_days = cal.monthdayscalendar(year, month)
    mn = ["一月", "二月", "三月", "四月", "五月", "六月",
          "七月", "八月", "九月", "十月", "十一月", "十二月"]
    wd_cn = ["日", "一", "二", "三", "四", "五", "六"]

    today = datetime.now().strftime("%Y-%m-%d")

    # 容器背景
    st.markdown("""
    <div style="
        background:linear-gradient(180deg,rgba(255,255,255,0.7) 0%,rgba(255,248,240,0.75) 100%);
        border:1px solid rgba(243,213,192,0.4);border-radius:14px;
        padding:10px 10px 6px;margin-bottom:4px;
        box-shadow:0 2px 12px rgba(139,111,94,0.06);
    ">
    """, unsafe_allow_html=True)
    st.markdown('<div style="text-align:center;font-size:14px;font-weight:700;color:#5C4033;margin-bottom:6px;letter-spacing:3px;">{} {}</div>'.format(mn[month-1], year), unsafe_allow_html=True)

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
                    count = len(records_by_date.get(d, []))
                    is_sel = (d == sel_date)
                    is_today = (d == today)

                    # 标记
                    if count > 0 and not is_sel:
                        tag = " +{}".format(count) if count > 1 else " ·"
                    else:
                        tag = ""
                    label = str(day) + tag

                    if is_sel:
                        btn_class = "rcal-btn rcal-btn-sel"
                        btn_type = "primary"
                    elif is_today:
                        btn_class = "rcal-btn rcal-btn-today"
                        btn_type = "secondary"
                    else:
                        btn_class = "rcal-btn rcal-btn-normal"
                        btn_type = "secondary"

                    st.markdown('<div class="{}">'.format(btn_class), unsafe_allow_html=True)
                    if st.button(label, key="rcal_{}".format(d), type=btn_type, use_container_width=True):
                        st.session_state["record_selected_date"] = d
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

    # 图例
    st.markdown("""
    <div style="margin-top:8px;display:flex;align-items:center;justify-content:center;gap:12px;font-size:9px;color:#B8A090;">
        <span>· 有创作</span>
        <span>+N 创作较多</span>
        <span style="border:1px dashed #E8A87C;border-radius:4px;padding:0 4px;">虚线</span> 今天
    </div>
    """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


# ---- 单条记录卡片 ----
RECORD_CARD = """
<div style="
    background:GRADIENT;
    backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
    border:1px solid rgba(243,213,192,0.35);
    border-left:4px solid COLOR;
    border-radius:14px;padding:18px 20px;margin-bottom:12px;
    box-shadow:0 3px 14px rgba(139,111,94,0.05);
    transition:all 0.3s ease;
">
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
        <div style="
            width:36px;height:36px;border-radius:10px;
            background:linear-gradient(135deg,COLOR22,COLOR10);
            display:flex;align-items:center;justify-content:center;font-size:18px;
        ">ICON</div>
        <div>
            <div style="font-size:14px;font-weight:700;color:#5C4033;">TYPE</div>
            <div style="font-size:11px;color:#B8A090;">TOPIC</div>
        </div>
        <div style="margin-left:auto;font-size:11px;color:#C9A88C;background:rgba(243,213,192,0.3);padding:3px 10px;border-radius:999px;">TIME</div>
    </div>
    <div style="font-size:13px;color:#6B5344;line-height:1.7;padding:4px 0;">PREVIEW</div>
</div>
"""


# ---- 日期分组头部 ----
DATE_HEADER = """
<div style="
    display:flex;align-items:center;gap:12px;
    margin:20px 0 12px 0;padding:10px 0;
">
    <div style="
        width:42px;height:42px;border-radius:12px;
        background:linear-gradient(135deg,#E8A87C30,#D4A57420);
        display:flex;align-items:center;justify-content:center;font-size:20px;
    ">📅</div>
    <div>
        <div style="font-size:15px;font-weight:700;color:#5C4033;">DATE</div>
        <div style="font-size:11px;color:#B8A090;">共 COUNT 条创作记录</div>
    </div>
</div>
"""


def record_page():
    """创作记录主页面"""
    render_header("📊", "创作记录档案", "回顾你与 AI 共同创作的每一份灵感成果")

    history = st.session_state.get("gen_history", [])
    records_by_date = _get_records_by_date()

    if not history:
        st.info("📭 **还没有创作记录** — 去生成企划书、内容或视觉方案，记录会自动出现在这里")
        return

    # ======== 渲染日历样式 ========
    st.markdown(CAL_STYLE, unsafe_allow_html=True)

    # ======== 月历视图 ========
    now = datetime.now()
    view_year = st.session_state.get("record_view_year", now.year)
    view_month = st.session_state.get("record_view_month", now.month)
    sel = st.session_state.get("record_selected_date", now.strftime("%Y-%m-%d"))

    _render_calendar(view_year, view_month, records_by_date, sel)

    # 月份切换 + 回到今天
    c1, c2, c3 = st.columns([1, 2, 1])
    with c1:
        if st.button("◀ 上月", key="prev_month_record", use_container_width=True):
            if view_month == 1:
                st.session_state["record_view_month"] = 12
                st.session_state["record_view_year"] = view_year - 1
            else:
                st.session_state["record_view_month"] = view_month - 1
            st.rerun()
    with c2:
        if st.button("📍 今天", key="record_today_btn", use_container_width=True):
            st.session_state["record_view_year"] = now.year
            st.session_state["record_view_month"] = now.month
            st.session_state["record_selected_date"] = now.strftime("%Y-%m-%d")
            st.rerun()
    with c3:
        if st.button("下月 ▶", key="next_month_record", use_container_width=True):
            if view_month == 12:
                st.session_state["record_view_month"] = 1
                st.session_state["record_view_year"] = view_year + 1
            else:
                st.session_state["record_view_month"] = view_month + 1
            st.rerun()

    st.markdown("---")

    # ======== 当前查看日期 + 统计 ========
    col_info, col_stats = st.columns([3, 2])
    with col_info:
        current_sel = st.session_state.get("record_selected_date", "")
        st.markdown("""
        <div style="
            background:linear-gradient(180deg,rgba(255,255,255,0.6) 0%,rgba(255,248,240,0.65) 100%);
            border:1px solid rgba(243,213,192,0.35);border-radius:14px;
            padding:12px 16px;
        ">
            <div style="font-size:11px;color:#B8A090;margin-bottom:2px;">📅 当前日期</div>
            <div style="font-size:16px;font-weight:700;color:#5C4033;">{}</div>
        </div>
        """.format(current_sel), unsafe_allow_html=True)
    with col_stats:
        st.markdown("""
        <div style="
            background:rgba(255,255,255,0.5);backdrop-filter:blur(8px);
            border-radius:14px;padding:12px 16px;text-align:center;
            border:1px solid rgba(243,213,192,0.3);
        ">
            <div style="font-size:24px;font-weight:800;color:#E8A87C;">TOTAL</div>
            <div style="font-size:11px;color:#B8A090;">条创作记录</div>
        </div>
        """.replace("TOTAL", str(len(history))), unsafe_allow_html=True)

    # ======== 渲染记录列表（只显示选中的那一天）=======
    sel_date = st.session_state.get("record_selected_date", "")
    display_dates = [sel_date] if sel_date else sorted(records_by_date.keys(), reverse=True)

    found_any = False
    for date_str in display_dates:
        recs = records_by_date.get(date_str, [])
        if not recs:
            continue
        found_any = True

        # 日期头部
        header = DATE_HEADER.replace("DATE", date_str).replace("COUNT", str(len(recs)))
        st.markdown(header, unsafe_allow_html=True)

        for rec in recs:
            rec_type = rec.get("type", "未知")
            meta = TYPE_META.get(rec_type, {"icon": "📌", "color": "#B8A090",
                                             "gradient": "rgba(255,255,255,0.4)"})
            time_only = rec.get("timestamp", "")[11:16] if len(rec.get("timestamp", "")) >= 16 else ""

            card = RECORD_CARD
            card = card.replace("GRADIENT", meta["gradient"])
            card = card.replace("COLOR22", meta["color"] + "22")
            card = card.replace("COLOR10", meta["color"] + "10")
            card = card.replace("COLOR", meta["color"])
            card = card.replace("ICON", meta["icon"])
            card = card.replace("TYPE", rec_type)
            card = card.replace("TOPIC", rec.get("topic", ""))
            card = card.replace("TIME", time_only)
            card = card.replace("PREVIEW", rec.get("content", ""))
            st.markdown(card, unsafe_allow_html=True)

            # 展开查看完整内容
            with st.expander("📄 查看完整内容"):
                full = rec.get("full_content", rec.get("content", ""))
                st.markdown(full)

    if not found_any:
        # 选择了日期但没有记录 → "未找到内容"
        st.info("📭 **未找到内容** — 这一天还没有 AI 创作记录")

    # ======== 底部操作 ========
    st.markdown("---")
    col_clr, _ = st.columns([1, 3])
    with col_clr:
        if st.button("🧹 清空所有记录", use_container_width=True, key="clear_all_records"):
            st.session_state["gen_history"] = []
            st.success("已清空所有创作记录")
            st.rerun()
