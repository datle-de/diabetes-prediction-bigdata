HƯỚNG DẪN CÀI ĐẶT VÀ SỬ DỤNG
Đề tài: Xây dựng hệ thống dự đoán nguy cơ mắc bệnh tiểu đường
Nhóm 10 - Lê Trần Tiến Đạt (22DH110719), Vũ Hồng Huy (24DH113458)


================================================================
1. YÊU CẦU MÔI TRƯỜNG
================================================================
Windows 10/11, Python 3.11 trở lên, MongoDB Community Server chạy tại
localhost cổng 27017.

Không cần Hadoop, Spark hay Java. Hai job MapReduce viết bằng Python thuần.


================================================================
2. CÀI ĐẶT
================================================================
Mở PowerShell tại thư mục mã nguồn:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

requirements.txt gồm 4 thư viện: pymongo, streamlit, pandas, ipykernel.


================================================================
3. THỨ TỰ CHẠY
================================================================
    python load_mongo.py        (bước 1)
    python job1.py              (bước 2)
    streamlit run app.py        (bước 3)

Bước 1 nạp dữ liệu, chỉ chạy một lần. Đọc data/diabetes_prediction_dataset.csv,
khử trùng lặp, ghi vào MongoDB và đánh index cho 9 trường dùng để lọc. Kết quả:

    Đọc 100000 dòng, khử trùng lặp còn 96146
    Đã nạp 96146 bệnh nhân vào diabetes.patients, trong đó 8482 ca mắc (8.82%)
    Đã đánh index cho 9 trường dùng để lọc

Bước 2 chạy job thống kê, chỉ chạy lại khi dữ liệu thay đổi. Kết quả:

    InputFormat: đọc 96146 bệnh nhân từ diabetes.patients
    map: phát ra 769168 cặp (khóa, giá trị)
    gom theo khóa: 27 khóa
    OutputFormat: ghi 27 dòng vào diabetes.thong_ke

sau đó in bảng tỷ lệ mắc theo từng nhóm chỉ số.

Bước 3 mở giao diện tại http://localhost:8501

Lệnh phụ, không dùng khi demo:

    python job2.py      chạy phần đánh giá chức năng dự đoán, in ma trận nhầm
                        lẫn và bốn độ đo. Mất vài phút vì chấm 1.000 hồ sơ.


================================================================
4. SỬ DỤNG GIAO DIỆN
================================================================
Tab Thống kê
    Tám bảng, mỗi chỉ số một bảng kèm biểu đồ cột tỷ lệ mắc. Dữ liệu đọc từ
    collection thong_ke mà job1.py đã ghi sẵn.

Tab Tìm kiếm, lọc
    Đặt điều kiện trên từng chỉ số bằng ô chọn và thanh trượt. Hệ thống hiển thị
    tổng số bệnh nhân khớp điều kiện và liệt kê tối đa 200 dòng đầu.

Tab Dự đoán
    Nhập tám chỉ số của một người rồi bấm nút Dự đoán. Hệ thống trả về nhãn dự
    đoán, số phiếu mắc trên 5, kèm bảng 5 bệnh nhân gần nhất và chỉ số của họ.


================================================================
5. DỮ LIỆU TEST
================================================================
5.1 Tab Dự đoán

    Chỉ số               Hồ sơ A            Hồ sơ B
    ------------------------------------------------------
    Giới tính            Female             Male
    Tuổi                 25                 70
    BMI                  21.0               35.0
    Tiền sử hút thuốc    never              former
    HbA1c                4.8                8.0
    Đường huyết          90                 220
    Cao huyết áp         không tích         tích chọn
    Bệnh tim             không tích         tích chọn
    ------------------------------------------------------
    Kết quả              0/5 KHÔNG MẮC      5/5 MẮC

5.2 Tab Tìm kiếm, lọc
    Giới tính = Male, Tuổi từ 60 đến 100, Chẩn đoán = Mắc (1)
    Kết quả: 2.326 bệnh nhân.

5.3 Kết quả chạy python job2.py
    Train 67.303 / Test 28.843, chấm trên 1.000 hồ sơ.
    TP = 53, FN = 29, FP = 5, TN = 913.
    Accuracy 96,60% - Precision 91,38% - Recall 64,63% - F1 75,71%.
    Mốc đoán tất cả đều khỏe: accuracy 91,80%, recall 0%.

    Các số trên tái lập được vì hạt giống ngẫu nhiên cố định (SEED = 42).


================================================================
6. CẤU TRÚC MÃ NGUỒN
================================================================
    config.py       Đường dẫn CSV, kết nối MongoDB, tên hai collection, ngưỡng
                    phân nhóm chỉ số.

    load_mongo.py   Nạp CSV vào MongoDB, khử trùng lặp, đánh index.

    job1.py         Job 1 - Thống kê, theo mô hình MapReduce.
                    doc_input      InputFormat, đọc từ MongoDB
                    map_fn         mỗi bệnh nhân phát ra 8 cặp (khóa, giá trị)
                    gom_theo_khoa  gom các cặp cùng khóa
                    reduce_fn      cộng thành số người, số mắc, tỷ lệ mắc
                    ghi_output     OutputFormat, ghi collection thong_ke

    job2.py         Job 2 - Dự đoán bằng k láng giềng gần nhất, k = 5.
                    doc_input          InputFormat
                    tach_train_test    chia 70-30 để đánh giá
                    thong_ke_chuan_hoa mean, std tính từ tập train
                    vector             mã hóa bệnh nhân thành vectơ 15 chiều
                    khoang_cach        khoảng cách Euclid
                    map_fn             mỗi bệnh nhân -> (khoảng cách, hồ sơ)
                    reduce_fn          lấy 5 gần nhất rồi bỏ phiếu đa số
                    danh_gia           ma trận nhầm lẫn và bốn độ đo

    app.py          Giao diện Streamlit ba tab.

    eda.ipynb       Notebook khảo sát dữ liệu thô ở bước tiền xử lý.

    data/           Bộ dữ liệu gốc, 100.000 bản ghi, nguồn Kaggle
                    (tác giả Mohammed Mustafa).
