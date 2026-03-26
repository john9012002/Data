import pandas as pd

# Từ điển tổng lực cho tất cả các nguồn
keywords_y_te = [
    "thuoc", "panadol", "efferalgan", "vx", "cat lieu", "siro", "vitamin", 
    "c sui", "vien sui", "khau trang", "nuoc muoi", "urgo", "bang ca nhan", 
    "diana", "kotex", "bvs", "bang ve sinh", "con y te", "dau gio", "listerine"
]

# Danh sách nhận diện nhà thuốc (từ chuỗi đến tiệm lẻ)
dau_hieu_nha_thuoc = ["pharmacity", "long chau", "an khang", "nha thuoc", "quay thuoc", "tiem thuoc"]

def phan_loai_tong_luc(row):
    dia_diem = str(row['Địa điểm']).lower()
    items = str(row['Items']).lower()
    
    # 1. Kiểm tra nếu địa điểm có chữ "Nhà thuốc" hoặc tên chuỗi
    is_nha_thuoc = any(nt in dia_diem for nt in dau_hieu_nha_thuoc)
    
    # 2. Kiểm tra nếu tên sản phẩm chứa từ khóa y tế
    has_medical_item = any(kw in items for kw in keywords_y_te)
    
    if is_nha_thuoc or has_medical_item:
        return "Y tế & Sức khỏe"
    return "Ngành khác"

# Đọc file và áp dụng
df = pd.read_csv('Data.txt', sep='\t') # Chỉnh lại sep nếu cần
df['Nganh_Hang'] = df.apply(phan_loai_tong_luc, axis=1)

# Xuất kết quả các dòng Y tế để kiểm tra
df_y_te = df[df['Nganh_Hang'] == "Y tế & Sức khỏe"]
df_y_te.to_excel("Tat_Ca_Y_Te.xlsx", index=False)