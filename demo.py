import pandas as pd
import re

# 1. Danh sách từ khóa phân ngành (Bổ sung cả có dấu và không dấu)
danh_muc = {
    "Đồ uống": ["Tra", "Trà", "Bac Xiu", "Bạc xỉu", "PhinDi", "Cafe", "Cà phê", "Pepsi", "Coca", "Nuoc suoi"],
    "Quần áo": ["Ao ", "Áo", "Quan ", "Quần", "Tui xach", "Túi xách", "Non ", "Nón", "Tat ", "Vớ"],
    "Di chuyển": ["Ve di xe buyt", "Vé đi xe buýt", "Xang", "Xăng", "Grab", "Be ", "Bus"],
    "Ăn uống": ["Mi tron", "Mì trộn", "Com ", "Cơm", "Banh mi", "Bánh mì", "Pizza", "Mandu"],
    "Nhu yếu phẩm": ["Vim", "Ve sinh", "Vệ sinh", "Khan lanh", "Khăn lạnh", "Dau goi", "Dầu gội"]
}

def is_vietnamese_accented(text):
    """Kiểm tra xem chuỗi có chứa dấu tiếng Việt hay không"""
    accents = "àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ"
    return any(char in accents for char in text.lower())

def process_data(item_text):
    if pd.isna(item_text) or item_text == "":
        return "N/A", "Khác", ""
    
    # Bóc tách tên sản phẩm sạch
    match = re.search(r"name:\s*(.*?)(?:,\s*slg:|$)", str(item_text), re.IGNORECASE)
    if not match:
        return "N/A", "Khác", ""
        
    clean_name = match.group(1).replace('"', '').replace("'", "").strip()
    
    # Phân ngành
    nganh_hang = "Khác"
    for nganh, keywords in danh_muc.items():
        if any(kw.lower() in clean_name.lower() for kw in keywords):
            nganh_hang = nganh
            break
            
    # Kiểm tra xem có phải hàng "Không dấu" không
    khong_dau_val = ""
    if not is_vietnamese_accented(clean_name) and clean_name != "":
        khong_dau_val = clean_name
        
    return clean_name, nganh_hang, khong_dau_val

# 2. Đọc file (Sửa tên file nếu cần)
try:
    df = pd.read_csv('Data.txt', sep='\t', encoding='utf-16')
except:
    df = pd.read_csv('Data.txt', sep='\t', encoding='utf-8')

# 3. Chạy xử lý
results = df['Items'].apply(process_data)
df[['Ten_San_Pham', 'Nganh_Hang', 'Hang_Khong_Dau']] = pd.DataFrame(results.tolist(), index=df.index)

# 4. Xuất file Excel
df.to_excel("Bao_Cao_Chi_Tiet_V2.xlsx", index=False)
print("Đã xong! Kiểm tra cột 'Hang_Khong_Dau' trong file Excel mới.")
