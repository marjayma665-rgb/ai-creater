"""
工具函数模块：通用辅助功能。
"""

import streamlit as st
from datetime import datetime


def init_session_state():
    """初始化全局 session_state"""
    defaults = {
        "journal_entries": [],
        "daily_count": 0,
        "last_date": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def check_daily_limit(max_limit: int = 5) -> bool:
    """检查每日免费使用次数"""
    today = datetime.now().strftime("%Y-%m-%d")

    if st.session_state.get("last_date") != today:
        st.session_state["daily_count"] = 0
        st.session_state["last_date"] = today

    if st.session_state["daily_count"] >= max_limit:
        return False

    st.session_state["daily_count"] += 1
    return True


def get_daily_remaining(max_limit: int = 5) -> int:
    """获取剩余免费次数"""
    today = datetime.now().strftime("%Y-%m-%d")
    if st.session_state.get("last_date") != today:
        return max_limit
    return max(0, max_limit - st.session_state.get("daily_count", 0))
