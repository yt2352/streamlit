# app.py
from __future__ import annotations
import io, time
import streamlit as st
import pandas as pd
from parser import parse_uploaded

st.set_page_config(page_title="文件读取", page_icon="🧪", layout="wide")

st.markdown("""
<style>
.big-title { font-size: 1.9rem; font-weight: 700; line-height: 1.35; padding-top: 4px; margin-bottom: .3rem; }
.subtle { color: #6b7280; }
.block { border: 1px solid #e5e7eb; border-radius: 14px; padding: 1rem 1.2rem; background: #fff; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="big-title">文件读取</div>', unsafe_allow_html=True)
st.markdown('<div class="subtle">上传 Excel → 调用 5 步解析 → 预览与下载</div>', unsafe_allow_html=True)
st.divider()

left, right = st.columns([1.7, 1])
with left:
    st.markdown('<div class="block">', unsafe_allow_html=True)
    st.subheader("1. 上传文件")
    uploaded_file = st.file_uploader("仅支持 Excel（.xlsx / .xls）", type=["xlsx","xls"])
    st.markdown('</div>', unsafe_allow_html=True)

    # st.markdown('<div class="block">', unsafe_allow_html=True)
    # st.subheader("2) 参数（可选）")
    # threshold_ratio = st.slider("噪声筛选阈值比例 threshold_ratio", 0.0, 0.20, 0.03, 0.005)
    # st.caption("用于 Step 2：threshold = max(Intensity) × threshold_ratio；默认 0.03。")
    # st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="block">', unsafe_allow_html=True)
    st.subheader("2. 运行")
    run_btn = st.button("开始处理", type="primary", use_container_width=True, disabled=(uploaded_file is None))
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="block">', unsafe_allow_html=True)
    st.subheader("说明")
    st.markdown("""
- **必需列**：`Mass`, `Intensity`（你的脚本会根据是否存在 `rel.int.` 自动处理）  
- **5步流程**：删除 Intensity=0 → 噪声筛选 → 归一化生成 `rel.int.` → 特征提取 → 补充元数据  
- 最终表头在原脚本中未保存（`header=False`），已在前端自动补齐列名。
""")
    st.markdown('</div>', unsafe_allow_html=True)

st.divider()

if run_btn and uploaded_file is not None:
    try:
        with st.spinner("正在解析..."):
            df_final, meta = parse_uploaded(uploaded_file)

        if df_final is None or df_final.empty:
            st.error("解析后结果为空，请检查表头与数据（是否包含 Mass / Intensity 列）")
            st.stop()

        st.success(f"处理完成 ✅ 文件：{meta['filename']}  |  结果行数：{len(df_final)}")

        st.subheader("结果预览（完整特征）")
        st.dataframe(df_final, use_container_width=True, height=420)

        # 下载 “完整特征.xlsx”
        st.download_button(
            "下载完整特征.xlsx",
            data=meta["final_bytes"],
            file_name="完整特征.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

        # 下载所有中间产物
        st.download_button(
            "下载全部中间产物（ZIP）",
            data=meta["artifacts_zip"],
            file_name="解析过程产物.zip",
            mime="application/zip",
            use_container_width=True,
        )

    except Exception as e:
        st.error("处理失败")
        st.exception(e)
