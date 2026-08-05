"""
可视化企划书生成模块：AI 账号创意企划书的核心页面。
"""

import streamlit as st
from llm_service import llm_service
from ui_components import render_header, show_loading


def creative_plan_page():
    """账号创意企划书页面"""
    render_header("📋", "AI 可视化账号创意企划书",
                  "生成专属的全套IP创意方案，媲美专业MCN策划文档")

    # ---------- 如果已有生成结果，直接展示 ----------
    saved = st.session_state.get("saved_plan_result")
    if saved:
        st.success("✅ 企划书生成完成！")
        st.markdown("---")
        st.markdown(saved)
        st.markdown("---")
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            if st.button("🔄 重新生成企划书", use_container_width=True):
                del st.session_state["saved_plan_result"]
                del st.session_state["saved_plan_topic"]
                st.rerun()
        with col_r2:
            if st.button("🧹 清除此内容", use_container_width=True):
                del st.session_state["saved_plan_result"]
                del st.session_state["saved_plan_topic"]
                st.rerun()
        return

    # ---------- 填写表单 ----------
    with st.container():
        st.markdown("### 📝 请填写你的账号信息")

        col1, col2 = st.columns(2)
        with col1:
            field = st.selectbox(
                "赛道/领域",
                ["美妆护肤", "穿搭时尚", "美食探店", "家居生活",
                 "职场成长", "读书分享", "科技数码", "母婴育儿",
                 "情感心理", "摄影旅行", "健身运动", "其他"]
            )
            if field == "其他":
                field = st.text_input("请输入你的赛道")

            platform = st.selectbox(
                "目标平台",
                ["小红书", "抖音", "双平台运营"]
            )

        with col2:
            style = st.selectbox(
                "内容风格偏好",
                ["温柔治愈", "干货硬核", "幽默搞笑", "高级质感",
                 "文艺清新", "真实接地气", "酷飒个性"]
            )
            audience = st.text_input(
                "目标受众",
                placeholder="如：25-35岁职场女性、大学生、宝妈..."
            )

        strength = st.text_area(
            "你的特长或兴趣（选填）",
            placeholder="如：擅长化妆、热爱阅读、摄影爱好者...\n越详细，生成的方案越精准！",
            height=80
        )

        st.markdown("---")
        if st.button("🚀 生成我的专属企划书", type="primary", use_container_width=True):
            if not audience:
                st.warning("请至少填写目标受众")
                return

            with show_loading("AI 正在为你打造专属创意企划方案..."):
                result = llm_service.generate_plan(
                    field=field, platform=platform, style=style,
                    strength=strength, audience=audience,
                )

            # 持久化到 session_state
            st.session_state["saved_plan_result"] = result
            st.session_state["saved_plan_topic"] = field
            # 标记供日志使用
            st.session_state["last_plan"] = {
                "type": "账号创意企划书",
                "field": field,
                "platform": platform,
                "content": result,
            }

            st.success("✅ 企划书生成完成！")
            st.markdown("---")
            st.markdown(result)
