import pandas as pd
import unicodedata
import re
import os

def normalize(text):
    if not isinstance(text, str) or text.lower() in ("nan", "n/a", ""): 
        return ""
    text = text.lower().strip()
    # Khử dấu tiếng Việt
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = text.replace("đ", "d")
    # Giữ lại chữ và số, thay ký tự đặc biệt bằng khoảng trắng
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

# MAP NGÀNH HÀNG (Cập nhật theo nhu cầu báo cáo chuyên sâu)
PLACE_TYPE_MAP_ORIG = {
    "Coffee": "Cà phê & Đồ uống",
    "Trà sữa": "Cà phê & Đồ uống",
    "Quán ăn": "Ẩm thực",
    "Nhà hàng": "Ẩm thực",
    "Siêu thị": "Đi chợ & Siêu thị",
    "Tạp hóa": "Đi chợ & Siêu thị",
    "Nhà thuốc": "Y tế & Sức khỏe",
    "Mỹ phẩm": "Nhu yếu phẩm & Làm đẹp",
    "Cửa hàng đồ gia dụng": "Nhu yếu phẩm & Làm đẹp",
}

PLACE_NAME_RULES = [
    # Y tế & Sức khỏe (Gom các nhà thuốc lớn nhỏ)
    (r"\b(pharmacity|long chau|an khang|nha thuoc|quay thuoc|benh vien|clinic)\b", "Y tế & Sức khỏe"),
    
    # Đi chợ & Siêu thị
    (r"\b(winmart|bach hoa xanh|bhx|coop|lotte|aeon|mega market|go mien dong|emart)\b", "Đi chợ & Siêu thị"),
    (r"\b(circle k|circlek|gs25|family mart|ministop|7 eleven)\b", "Cửa hàng tiện lợi"),
    
    # Ẩm thực & Đồ uống
    (r"\b(highlands|starbucks|phuc long|the coffee house|coffee|cafe|ca phe|tra sua|gong cha|koi the)\b", "Cà phê & Đồ uống"),
    (r"\b(com |bun |pho |banh mi|jollibee|kfc|lotteria|pizza|shopeefood|grabfood)\b", "Ẩm thực"),
    
    # Dịch vụ & Khác
    (r"\b(xe buyt|bus|taxi|grab|be app|viettel post|shopee|lazada|tiki)\b", "Dịch vụ & Di chuyển"),
]

ITEM_RULES = [
    # Y tế (Bắt cả thuốc không dấu)
    (r"\b(panadol|efferalgan|vx|cat lieu|thuoc|siro|vitamin|c sui|vien sui|khau trang|nuoc muoi|bvs|diana|kotex)\b", "Y tế & Sức khỏe"),
    
    # Đi chợ (Sản phẩm tươi sống/gia vị)
    (r"\b(gia mam|trung ga|thit heo|thit bo|rau|cu cai|ca chua|tao|chuoi|sua tuoi|dau an|gia vi)\b", "Đi chợ & Siêu thị"),
    
    # Ăn uống
    (r"\b(bac xiu|hong tra|tra sua|coffee|com|bun|mi tron|snack|oreo|xuc xich|pizza)\b", "Ẩm thực & Đồ uống"),
    
    # Dịch vụ
    (r"\b(ve di xe buyt|ve xe|phi dich vu|cuoc ship)\b", "Dịch vụ & Di chuyển"),
    
    # Nhu yếu phẩm
    (r"\b(vim|sunlight|lifebuoy|dau goi|sua tam|tui nilon|khan lanh|giay ve sinh)\b", "Nhu yếu phẩm & Làm đẹp"),
]

def classify_row(row):
    # Lấy dữ liệu
    p_type = str(row.get("Loại địa điểm", ""))
    p_name = str(row.get("Địa điểm", ""))
    items = str(row.get("Items", ""))

    # BƯỚC 1: Check Loại địa điểm (Ưu tiên hàng đầu)
    if p_type in PLACE_TYPE_MAP_ORIG:
        return PLACE_TYPE_MAP_ORIG[p_type]

    # BƯỚC 2: Check Tên địa điểm (Brand rules)
    p_name_norm = normalize(p_name)
    for pattern, category in PLACE_NAME_RULES:
        if re.search(pattern, p_name_norm):
            return category

    # BƯỚC 3: Check Items (Product rules)
    # Tách lấy phần name trong Items (ví dụ: name: Vé đi xe buýt -> Vé đi xe buýt)
    item_names = re.findall(r"name:\s*(.*?)(?:,\s*slg:|$)", items, re.IGNORECASE)
    combined_items = " ".join(item_names)
    items_norm = normalize(combined_items)
    
    for pattern, category in ITEM_RULES:
        if re.search(pattern, items_norm):
            return category

    return "Khác"

def main():
    input_path = "Data.txt"
    output_path = "Data_Phan_Nganh_Chuan.xlsx"

    # Đọc dữ liệu với bẫy lỗi encoding
    try:
        df = pd.read_csv(input_path, sep="\t", encoding='utf-16')
    except:
        df = pd.read_csv(input_path, sep="\t", encoding='utf-8')

    print(f"Đã nạp {len(df)} hóa đơn.")

    # Thực hiện phân ngành
    df["Phân ngành"] = df.apply(classify_row, axis=1)

    # Thống kê nhanh
    print("\nThống kê phân ngành:")
    stats = df["Phân ngành"].value_counts(normalize=True) * 100
    for category, percent in stats.items():
        print(f"- {category}: {percent:.1f}%")

    # Xuất file
    df.to_excel(output_path, index=False)
    print(f"\nHoàn tất! File lưu tại: {output_path}")

if __name__ == "__main__":
    main()