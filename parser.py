# parser.py
from __future__ import annotations
import os , zipfile, tempfile
import pandas as pd

# 直接调用你现有的解析函数
from excel_jiexi import (
    remove_zero_intensity,
    noise_filter,
    normalize_intensity,
    extract_features_from_excel,
    add_metadata,
)

# 供 Streamlit 调用的统一入口
def parse_uploaded(uploaded_file, threshold_ratio: float = 0.03):
    """
    输入: Streamlit UploadedFile
    输出: (最终DataFrame, meta字典{final_bytes, artifacts_zip, filename})
    """
    tmpdir = tempfile.TemporaryDirectory()
    work = tmpdir.name

    # 1) 保存上传的 Excel
    in_name = uploaded_file.name
    if not in_name.lower().endswith((".xlsx", ".xls")):
        raise ValueError("请上传 Excel 文件（.xlsx/.xls）")
    in_path = os.path.join(work, "input.xlsx")
    with open(in_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    # 2) 逐步执行你的 5 个步骤到临时目录
    s1 = os.path.join(work, "step1_removed.xlsx")
    s2 = os.path.join(work, "step2_filtered.xlsx")
    s3 = os.path.join(work, "step3_normalized.xlsx")
    s4 = os.path.join(work, "step4_features.xlsx")
    s5 = os.path.join(work, "step5_full.xlsx")

    remove_zero_intensity(in_path, s1)
    noise_filter(s1, s2, threshold_ratio=threshold_ratio)
    normalize_intensity(s2, s3)
    extract_features_from_excel(s3, s4)
    add_metadata(s4, s5)  # 注意：你的函数这里 header=False 写出

    # 3) 读取最终结果（由于 header=False，这里补齐列名）
    df = pd.read_excel(s5, header=None)
    cols = [
        "PN","ID","BP","BPP","MaxM","MaxMP","MinM","MM","MSD","IM","ISD",
        "Retention Time (min)","Collision Energy (eV)",
        "Precursor Type (1 for positive/0 for negative)"
    ]
    if df.shape[1] == len(cols):
        df.columns = cols

    # 4) 打包所有中间产物，便于下载
    zip_path = os.path.join(work, "all_artifacts.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for p in [in_path, s1, s2, s3, s4, s5]:
            z.write(p, arcname=os.path.basename(p))

    with open(s5, "rb") as f:
        final_bytes = f.read()
    with open(zip_path, "rb") as f:
        artifacts_zip = f.read()

    meta = {
        "filename": in_name,
        "final_bytes": final_bytes,          # 完整特征.xlsx
        "artifacts_zip": artifacts_zip,      # 含所有中间产物
    }
    return df, meta
