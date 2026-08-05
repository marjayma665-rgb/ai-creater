"""
单篇创意内容生成模块：AI 原创内容创作页面。
"""

import streamlit as st
from llm_service import llm_service
from ui_components import render_header, show_loading


def content_gen_page():
    """单篇内容生成页面"""
    render_header("✍️", "AI 单篇创意内容生成",
                  "原创情绪型文案，适配小红书/抖音双平台")

    # ---------- 如果已有生成结果，直接展示 ----------
    saved = st.session_state.get("saved_content_result")
    if saved:
        st.success("✅ 内容生成完成！")
        st.markdown("---")
        st.markdown(saved)
        st.markdown("---")
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            if st.button("🔄 重新生成内容", use_container_width=True):
                del st.session_state["saved_content_result"]
                del st.session_state["saved_content_topic"]
                st.rerun()
        with col_r2:
            if st.button("🧹 清除此内容", use_container_width=True):
                del st.session_state["saved_content_result"]
                del st.session_state["saved_content_topic"]
                st.rerun()
        return

    # ---------- 填写表单 ----------
    with st.container():
        st.markdown("### 📝 创作需求")

        col1, col2 = st.columns(2)
        with col1:
            topic = st.text_input(
                "主题/选题",
                placeholder="如：上班族一周穿搭合集"
            )
            platform = st.selectbox(
                "目标平台",
                ["小红书", "抖音"]
            )

        with col2:
            content_type = st.selectbox(
                "内容类型",
                ["图文笔记", "短视频脚本", "口播稿", "Vlog大纲"]
            )
            style = st.selectbox(
                "表达风格",
                ["温柔治愈", "干货硬核", "幽默搞笑", "真实接地气",
                 "文艺清新", "高级质感"]
            )

        message = st.text_area(
            "你想传达的核心信息",
            placeholder="简述这篇内容想表达什么、给读者什么价值...",
            height=80
        )

        st.markdown("---")
        if st.button("✨ 生成原创内容", type="primary", use_container_width=True):
            if not topic or not message:
                st.warning("请填写主题和核心信息")
                return

            with show_loading("AI 正在为你创作爆款内容..."):
                result = llm_service.generate_content(
                    topic=topic, platform=platform,
                    content_type=content_type, style=style, message=message,
                )

            # 持久化到 session_state
            st.session_state["saved_content_result"] = result
            st.session_state["saved_content_topic"] = topic
            st.session_state["last_content"] = {
                "type": "单篇内容",
                "topic": topic,
                "platform": platform,
                "content": result,
            }

            st.success("✅ 内容生成完成！")
            st.markdown("---")
            st.markdown(result)
