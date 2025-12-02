import pandas as pd
import numpy as np
import re


file_path = "Sample_task2.csv"

df = pd.read_csv(
    file_path,
    encoding="cp1252",      # nếu lỗi, thử đổi thành "utf-8-sig"
    sep=None,              
    engine="python",       
    on_bad_lines="skip"     
)

print("Đọc file CSV thành công, số dòng:", len(df))
print("Các cột:", list(df.columns))

TB_COL        = "TB"
AIB_COL       = "AIB"
TRUE_BAND_COL = "True Band"
AI_BAND_COL   = "AI Band"


def extract_scores(text):
    """
    Tách điểm của 4 tiêu chí từ chuỗi dạng:
    'Task Response: 4 Coherence & Cohesion: 4 Lexical Resource: 5 Grammatical Range and Accuracy: 5'
    """
    if pd.isna(text):
        return {}
    text = str(text)

    patterns = {
        "Task Response": r"Task\s*Response[:\-]?\s*([\d\.]+)",
        "Coherence & Cohesion": r"Coherence\s*(?:&|and)\s*Cohesion[:\-]?\s*([\d\.]+)",
        "Lexical Resource": r"Lexical\s*Resource[:\-]?\s*([\d\.]+)",
        "Grammatical Range and Accuracy": r"Grammatical\s*Range\s*and\s*Accuracy[:\-]?\s*([\d\.]+)",
    }

    result = {}
    for crit, pat in patterns.items():
        m = re.search(pat, text, flags=re.IGNORECASE)
        result[crit] = float(m.group(1)) if m else np.nan
    return result

# ==========================
# 4. TÁCH 4 TIÊU CHÍ CHO TB VÀ AIB
# ==========================
tb_scores  = df[TB_COL].apply(extract_scores).apply(pd.Series)
aib_scores = df[AIB_COL].apply(extract_scores).apply(pd.Series)

tb_scores.columns  = [c + " (TB)" for c in tb_scores.columns]
aib_scores.columns = [c + " (AIB)" for c in aib_scores.columns]

merged = pd.concat([df, tb_scores, aib_scores], axis=1)

# ==========================
# 5. TÍNH CHÊNH LỆCH AIB – TB THEO TỪNG TIÊU CHÍ
# ==========================
CRITERIA = [
    "Task Response",
    "Coherence & Cohesion",
    "Lexical Resource",
    "Grammatical Range and Accuracy",
]

for crit in CRITERIA:
    merged[f"Diff {crit}"] = merged[f"{crit} (AIB)"] - merged[f"{crit} (TB)"]
    merged[f"|Diff {crit}|"] = merged[f"Diff {crit}"].abs()

# ==========================
# 6. SO SÁNH TRUE BAND – AI BAND (TỔNG BAND)
# ==========================
def to_float(x):
    if pd.isna(x):
        return np.nan
    s = str(x).replace(",", ".")
    m = re.search(r"[-+]?\d*\.?\d+", s)
    return float(m.group()) if m else np.nan

merged["TrueBand_num"] = df[TRUE_BAND_COL].apply(to_float)
merged["AIBand_num"]   = df[AI_BAND_COL].apply(to_float)

merged["Diff Band"]   = merged["AIBand_num"] - merged["TrueBand_num"]
merged["|Diff Band|"] = merged["Diff Band"].abs()

# ==========================
# 7. TÓM TẮT TRUNG BÌNH THEO TIÊU CHÍ
# ==========================
summary = {
    "Tiêu chí": [],
    "TB_mean": [],
    "AIB_mean": [],
    "Mean(AIB - TB)": [],
}

for crit in CRITERIA:
    tb_mean  = merged[f"{crit} (TB)"].mean()
    aib_mean = merged[f"{crit} (AIB)"].mean()
    diff_mean = aib_mean - tb_mean

    summary["Tiêu chí"].append(crit)
    summary["TB_mean"].append(tb_mean)
    summary["AIB_mean"].append(aib_mean)
    summary["Mean(AIB - TB)"].append(diff_mean)

summary_df = pd.DataFrame(summary)

max_row = summary_df.loc[summary_df["Mean(AIB - TB)"].abs().idxmax()]
min_row = summary_df.loc[summary_df["Mean(AIB - TB)"].abs().idxmin()]

print("\n===== SO SÁNH TB – AIB THEO TIÊU CHÍ (TRUNG BÌNH) =====")
print(summary_df)

print("\n🔺 Lệch TB–AIB nhiều nhất:",
      max_row["Tiêu chí"], f"({max_row['Mean(AIB - TB)']:.2f})")
print("🔻 Giống nhau nhất TB–AIB:",
      min_row["Tiêu chí"], f"({min_row['Mean(AIB - TB)']:.2f})")


print("\n===== SO SÁNH TRUE BAND – AI BAND (TỔNG BAND) =====")
print("True Band mean:", merged["TrueBand_num"].mean())
print("AI Band mean  :", merged["AIBand_num"].mean())
print("Mean(AI Band - True Band):",
      (merged["AIBand_num"] - merged["TrueBand_num"]).mean())

merged.to_csv("ket_qua_so_sanh_chi_tiet.csv", index=False, encoding="utf-8-sig")
summary_df.to_csv("tong_hop_theo_tieu_chi.csv", index=False, encoding="utf-8-sig")

print("\nĐã lưu file:")
print("  - ket_qua_so_sanh_chi_tiet.csv")
print("  - tong_hop_theo_tieu_chi.csv")
