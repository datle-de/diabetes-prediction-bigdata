# Hệ thống dự đoán nguy cơ tiểu đường

Đồ án học phần Dữ liệu lớn. Tầng xử lý gồm ba job viết theo mô hình phân bố dữ liệu
Concept 1: hàm `map()`, `combine()`, `partition()`, `shuffle()`, `reduce()` tự cài bằng
Python thuần, không gọi thư viện xử lý phân tán.

## Yêu cầu

- Python 3.11 trở lên
- MongoDB Community Server, chạy tại `localhost:27017`

## Cài đặt

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Chạy

```
python load_mongo.py        nạp CSV vào MongoDB, chỉ chạy một lần
streamlit run app.py        mở giao diện tại localhost:8501
```

Chạy riêng từng job để xem kết quả in ra màn hình:

| Lệnh | Kết quả |
| --- | --- |
| `python job1.py` | Bảng tỷ lệ mắc theo từng nhóm chỉ số |
| `python job2.py` | Ma trận nhầm lẫn và bốn độ đo của chức năng dự đoán |
| `python job3.py` | Lọc bệnh nhân theo bộ điều kiện ví dụ trong file |

Notebook khảo sát dữ liệu: mở `eda.ipynb` trong VS Code, chọn kernel `.venv`,
chạy Restart and Run All.

## Giao diện

| Tab | Chức năng | Job |
| --- | --- | --- |
| Thống kê | Bảng và biểu đồ tỷ lệ mắc theo từng nhóm chỉ số | Job 1 |
| Tìm kiếm - lọc | Lọc bệnh nhân theo điều kiện trên từng chỉ số. Cột chẩn đoán là nhãn có sẵn trong dữ liệu | Job 3 |
| Dự đoán | Nhập chỉ số một người, trả về nhãn dự đoán và 5 bệnh nhân gần nhất dùng để suy ra nhãn đó | Job 2 |

## Dữ liệu

`data/diabetes_prediction_dataset.csv` - 100.000 bản ghi, 9 trường, nguồn Kaggle
(tác giả Mohammed Mustafa). Sau khử trùng lặp còn 96.146 bản ghi nạp vào MongoDB.

## Dữ liệu test

Tab Dự đoán:

| Trường | Hồ sơ A | Hồ sơ B |
| --- | --- | --- |
| Giới tính | Female | Male |
| Tuổi | 25 | 70 |
| BMI | 21.0 | 35.0 |
| Hút thuốc | never | former |
| HbA1c | 4.8 | 8.0 |
| Đường huyết | 90 | 220 |
| Cao huyết áp | không | có |
| Bệnh tim | không | có |
| Kết quả | 0/5 - KHÔNG MẮC | 5/5 - MẮC |

Tab Tìm kiếm - lọc: tuổi 60 đến 120, giới tính Male, chẩn đoán Mắc (1) cho 2.326 bệnh nhân.

## Mã nguồn

| File | Nội dung |
| --- | --- |
| `config.py` | Đường dẫn, kết nối MongoDB, ngưỡng phân nhóm |
| `load_mongo.py` | Nạp CSV vào MongoDB, khử trùng lặp |
| `job1.py` | Job 1 - thống kê tỷ lệ mắc |
| `job2.py` | Job 2 - dự đoán bằng k láng giềng gần nhất |
| `job3.py` | Job 3 - tìm kiếm, lọc |
| `app.py` | Giao diện Streamlit ba chức năng |
| `eda.ipynb` | Khảo sát dữ liệu thô |
