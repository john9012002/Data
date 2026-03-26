import pandas as pd
import unicodedata
import re

def normalize(text):
    if not isinstance(text, str) or text.lower() in ("nan", "n/a", ""): 
        return ""
    text = text.lower().strip()
    # Khử dấu tiếng Việt để so khớp chính xác
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = text.replace("đ", "d")
    return re.sub(r"\s+", " ", text).strip()

# CẤU TRÚC PHÂN LOẠI CHI TIẾT THEO ITEMS (GOOGLE PRODUCT TAXONOMY)
ITEM_HIERARCHY_RULES = [
    # --- Y TẾ & SỨC KHỎE ---
    (r"\b(panadol|actadol|efferalgan|hapacol|paracetamol|ha sot|giam dau)\b", "Sức khỏe > Dược phẩm > Thuốc giảm đau & Hạ sốt"),
    (r"\b(vx|cat lieu|lieu cam|lieu thuoc|thuoc cam)\b", "Sức khỏe > Dược phẩm > Thuốc kê đơn & Cắt liều"),
    (r"\b(vitamin|c sui|vien sui|enervon|berocca|multi vitamin)\b", "Sức khỏe > Thực phẩm chức năng > Vitamin & Khoáng chất"),
    (r"\b(khau trang|urgo|bang ca nhan|nuoc muoi|sat khuan|con 70|gac y te)\b", "Sức khỏe > Vật tư y tế > Dụng cụ sơ cứu & Bảo vệ"),
    (r"\b(bvs|diana|kotex|laurier|bang ve sinh|bang quan)\b", "Sức khỏe > Chăm sóc cá nhân > Vệ sinh phụ nữ"),
    (r"\b(dung dich ve sinh|phytogyno|da huong)\b", "Sức khỏe > Chăm sóc cá nhân > Vệ sinh phụ khoa"),

    # --- ĂN UỐNG ---
    (r"\b(coffee|ca phe|bac xiu|phin di|espresso|capuchino)\b", "Ẩm thực > Đồ uống > Cà phê"),
    (r"\b(tra sua|hong tra|matcha|topping|tra dao|tra vai|tra thach)\b", "Ẩm thực > Đồ uống > Trà pha chế"),
    (r"\b(com|bun|pho|hu tieu|mi tron|mi cay|banh canh)\b", "Ẩm thực > Thực phẩm chế biến > Món ăn chính"),
    (r"\b(snack|oreo|xuc xich|keo|bimbim|lays|oishi|banh quy)\b", "Ẩm thực > Thực phẩm đóng gói > Đồ ăn vặt"),
    (r"\b(nuoc suoi|aquafina|lavie|dasani)\b", "Ẩm thực > Đồ uống > Nước đóng chai"),

    # --- DỊCH VỤ & KHÁC ---
    (r"\b(ve di xe buyt|ve xe|ve buyt|phi dich vu|phi ship|cuoc van chuyen)\b", "Dịch vụ > Vận tải > Giao thông & Di chuyển"),
    (r"\b(tui nilon|tui xach|tui giay)\b", "Vật dụng > Bao bì > Túi đựng"),
]

def classify_by_item(row):
    items_raw = str(row.get("Items", "")).lower()
    
    # 1. Trích xuất tên sản phẩm từ chuỗi "name: ..., slg: ..."
    # Sử dụng Regex để lấy nội dung nằm giữa 'name:' và dấu phẩy hoặc cuối dòng
    item_names = re.findall(r"name:\s*(.*?)(?:,\s*slg:|$)", items_raw)
    
    if not item_names:
        return "Khác > Chưa xác định > Không có tên món"

    # Kết hợp các tên món và chuẩn hóa
    combined_items = normalize(" ".join(item_names))

    # 2. So khớp với bộ quy tắc phân tầng
    for pattern, category in ITEM_HIERARCHY_RULES:
        if re.search(pattern, combined_items):
            return category

    return "Khác > Sản phẩm khác > Chưa phân loại"

# --- ĐỌC DỮ LIỆU VÀ XUẤT BÁO CÁO ---
input_file = "Data.txt"
encodings = ['utf-8', 'latin1', 'utf-16']

df = None
for enc in encodings:
    try:
        df = pd.read_csv(input_file, sep="\t", encoding=enc)
        break
    except:
        continue

if df is not None:
    # Áp dụng phân loại
    df["Google_Product_Category"] = df.apply(classify_by_item, axis=1)

    # Tách tầng để làm báo cáo Pivot Table dễ dàng
    split_levels = df["Google_Product_Category"].str.split(" > ", expand=True)
    df["Ngành lớn (L1)"] = split_levels[0]
    df["Nhóm ngành (L2)"] = split_levels[1]
    df["Loại SP (L3)"] = split_levels[2]

    # Lưu kết quả
    df.to_excel("Phan_Loai_Theo_Items.xlsx", index=False)
    print("Thành công! File Phan_Loai_Theo_Items.xlsx đã sẵn sàng.")