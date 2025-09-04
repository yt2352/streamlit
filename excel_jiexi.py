import pandas as pd
import numpy as np

# Step 1: 删除空白行
def remove_zero_intensity(input_file, output_file="删除处理后.xlsx"):
    df = pd.read_excel(input_file)
    if 'Intensity' not in df.columns:
        raise ValueError("文件中没有 'Intensity' 列")
    df = df[df['Intensity'] != 0].reset_index(drop=True)
    df.to_excel(output_file, index=False)
    print(f"删除 Intensity=0 行，保存到: {output_file}")
    return output_file

# Step 2: 噪声筛选
def noise_filter(input_file, output_file="噪声筛选后.xlsx", threshold_ratio=0.03):
    df = pd.read_excel(input_file)
    if 'Intensity' not in df.columns:
        raise ValueError("文件中没有 'Intensity' 列")
    threshold = df['Intensity'].max() * threshold_ratio
    df = df[df['Intensity'] >= threshold].reset_index(drop=True)
    df.to_excel(output_file, index=False)
    print(f"噪声筛选完成，保存到: {output_file}")
    return output_file

# Step 3: 归一化到 0-999
def normalize_intensity(input_file, output_file=None):
    if output_file is None:
        output_file = input_file.replace('.xlsx', '_归一化.xlsx')
    df = pd.read_excel(input_file)
    if 'Intensity' not in df.columns:
        raise ValueError("文件中没有 'Intensity' 列")
    df['rel.int.'] = (df['Intensity'] / df['Intensity'].max()) * 999
    df['rel.int.'] = df['rel.int.'].clip(upper=999).round().astype(int)
    df.to_excel(output_file, index=False)
    print(f"归一化完成，保存到: {output_file}")
    return output_file

# Step 4: 特征提取
def extract_features_from_excel(file_path, output_file="提取的特征.xlsx"):
    df = pd.read_excel(file_path)
    FF1 = df['Mass'].astype(float).tolist()
    FF2 = df['Intensity'].astype(float).tolist()
    FF3 = df['rel.int.'].astype(float).tolist() if 'rel.int.' in df else FF2

    PN = len(df)
    ID = max(FF3) / PN if PN > 0 else 0
    max_index = FF3.index(max(FF3))
    BP = FF1[max_index]
    BPP = BP - FF1[max_index-1] if max_index > 0 else 0
    MaxM = max(FF1)
    max_index_mz = FF1.index(MaxM)
    MaxMP = MaxM - FF1[max_index_mz-1] if max_index_mz > 0 else 0
    MinM = min(FF1)
    MM = np.mean(FF1)
    MSD = np.std(FF1)
    IM = np.mean(FF2)
    ISD = np.std(FF2)

    result = pd.DataFrame([{
        'PN': PN, 'ID': ID, 'BP': BP, 'BPP': BPP,
        'MaxM': MaxM, 'MaxMP': MaxMP, 'MinM': MinM,
        'MM': MM, 'MSD': MSD, 'IM': IM, 'ISD': ISD
    }])
    result.to_excel(output_file, index=False)
    print(f"特征提取完成，保存到: {output_file}")
    return output_file

# Step 5: 补充元数据列
def add_metadata(input_file="提取的特征.xlsx", output_file="完整特征.xlsx"):
    df = pd.read_excel(input_file)
    df['Retention Time (min)'] = 2.2
    df['Collision Energy (eV)'] = 30
    df['Precursor Type (1 for positive/0 for negative)'] = 1
    df.to_excel(output_file, index=False, header=False)
    print(f"添加元数据完成，保存到: {output_file}")
    return output_file

# ====== 主流程调用示例 ======
if __name__ == "__main__":
    file1 = remove_zero_intensity("0-奋乃静.xlsx")
    file2 = noise_filter(file1)
    file3 = normalize_intensity(file2)
    file4 = extract_features_from_excel(file3)
    file5 = add_metadata(file4)
