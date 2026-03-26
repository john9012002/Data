import pandas as pd
import unicodedata
import re

def clean_and_normalize(text):
    if not isinstance(text, str): return ""
    # 1. Chuyển chữ thường
    text = text.lower()
    # 2. Xóa các từ khóa hệ thống gây nhiễu
    text = re.sub(r"(name:|slg:|price:|\d+)", " ", text)
    # 3. Khử dấu tiếng Việt
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = text.replace("đ", "d")
    # 4. Xóa ký tự đặc biệt, chỉ giữ lại chữ cái
    text = re.sub(r"[^a-z\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

# BỘ QUY TẮC GOOGLE PRODUCT CATEGORY (Đã bao gồm từ không dấu & nhiễu)
RULES = [
    # Y TẾ & SỨC KHỎE
    (r"\b(panadol|hapacol|efferalgan|ha sot|giam dau|thuoc)\b", "Sức khỏe > Dược phẩm > Thuốc giảm đau"),
    (r"\b(vx|cat lieu|lieu cam|lieu thuoc)\b", "Sức khỏe > Dược phẩm > Thuốc kê đơn"),
    (r"\b(bvs|diana|kotex|bang ve sinh|bang ve sinh)\b", "Sức khỏe > Chăm sóc cá nhân > Vệ sinh phụ nữ"),
    
    # ĂN UỐNG (F&B)
    (r"\b(hong tra|ngo gia|phe phee|phuc long|highlands|tra sua|topping)\b", "Ẩm thực > Đồ uống > Trà & Cà phê"),
    (r"\b(bun dau|chi pheo|com tam|bun bo|lau ga|la e)\b", "Ẩm thực > Nhà hàng > Món ăn Việt Nam"),
    (r"\b(snack|oreo|lays|oishi|bimbim|xuc xich)\b", "Ẩm thực > Đồ ăn nhẹ > Đồ ăn vặt đóng gói"),

    # DỊCH VỤ & DI CHUYỂN (Xử lý các loại vé/nhiễu)
    (r"\b(ve di xe buyt|ve xe|ve buyt|bus ticket)\b", "Dịch vụ > Giao thông > Xe buýt"),
    (r"\b(phi dich vu|phi ship|cuoc van chuyen|tui nilon)\b", "Dịch vụ > Chi phí phụ > Phí hệ thống"),
]

def classify_noisy_data(row):
    # Lấy dữ liệu từ cả 3 cột để tránh mất dấu
    raw_items = str(row.get("Items", ""))
    raw_place = str(row.get("Địa điểm", ""))
    raw_type = str(row.get("Loại địa điểm", ""))
    
    # Tổng hợp và chuẩn hóa sạch sẽ
    combined_text = clean_and_normalize(f"{raw_items} {raw_place} {raw_type}")
    
    # Duyệt quy tắc
    for pattern, category in RULES:
        if re.search(pattern, combined_text):
            return category
            
    return "Khác > Chưa phân loại > Nhiễu hệ thống"

# --- ĐỌC FILE VỚI XỬ LÝ LỖI ---
for enc in ['utf-8', 'utf-16', 'latin1']:
    try:
        df = pd.read_csv("Data.txt", sep="\t", encoding=enc)
        print(f"Đã đọc file bằng: {enc}")
        break
    except: continue

# Thực hiện phân loại
df["Google_Category"] = df.apply(classify_noisy_data, axis=1)

# Tách tầng để báo cáo
levels = df["Google_Category"].str.split(" > ", expand=True)
df["Level 1"] = levels[0]
df["Level 2"] = levels[1]
df["Level 3"] = levels[2]

df.to_excel("Ket_Qua_Phan_Nganh_Chong_Nhieu.xlsx", index=False)