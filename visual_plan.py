"""
视觉配图创意模块：AI 视觉画面创意方案生成页面。
"""

import streamlit as st
from llm_service import llm_service
from ui_components import render_header, show_loading


def visual_plan_page():
    """视觉配图创意页面"""
    render_header("🎨", "AI 视觉配图创意企划",
                  "不止绘图关键词，提供完整画面创意方案")

    # ---------- 如果已有生成结果，直接展示 ----------
    saved = st.session_state.get("saved_visual_result")
    if saved:
        st.success("✅ 视觉方案生成完成！")
        st.markdown("---")
        st.markdown(saved)
        st.markdown("---")
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            if st.button("🔄 重新生成方案", use_container_width=True):
                del st.session_state["saved_visual_result"]
                del st.session_state["saved_visual_topic"]
                st.rerun()
        with col_r2:
            if st.button("🧹 清除此内容", use_container_width=True):
                del st.session_state["saved_visual_result"]
                del st.session_state["saved_visual_topic"]
                st.rerun()
        return

    # ---------- 填写表单 ----------
    with st.container():
        st.markdown("### 🎬 视觉需求")

        col1, col2 = st.columns(2)
        with col1:
            topic = st.text_input(
                "创作主题",
                placeholder="如：夏日通勤穿搭、治愈系早餐..."
            )
            style = st.selectbox(
                "账号风格",
                ["温柔治愈", "高级质感", "文艺清新",
                 "酷飒个性", "真实生活感", "极简高级"]
            )

        with col2:
            platform = st.selectbox(
                "目标平台",
                ["小红书", "抖音", "通用"]
            )
            image_count = st.slider(
                "配图数量",
                min_value=1, max_value=9, value=3
            )

        st.markdown("---")
        if st.button("🎨 生成视觉创意方案", type="primary", use_container_width=True):
            if not topic:
                st.warning("请填写创作主题")
                return

            with show_loading("AI 正在设计视觉创意方案..."):
                result = llm_service.generate_visual_plan(
                    topic=topic, style=style,
                    platform=platform, image_count=image_count,
                )

            # 持久化到 session_state
            st.session_state["saved_visual_result"] = result
            st.session_state["saved_visual_topic"] = topic
            st.session_state["last_visual"] = {
                "type": "视觉配图创意",
                "topic": topic,
                "platform": platform,
                "content": result,
            }

            st.success("✅ 视觉方案生成完成！")
            st.markdown("---")
            st.markdown(result)
