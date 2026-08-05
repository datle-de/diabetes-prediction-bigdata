HƯỚNG DẪN CÀI ĐẶT VÀ SỬ DỤNG
Đề tài: Xây dựng hệ thống dự đoán nguy cơ mắc bệnh tiểu đường
Nhóm 10 - Lê Trần Tiến Đạt (22DH110719), Vũ Hồng Huy (24DH113458)


================================================================
1. YÊU CẦU MÔI TRƯỜNG
================================================================
Windows 10/11, Python 3.11 trở lên, MongoDB Community Server chạy tại
localhost cổng 27017.

JDK 11 và Apache Hadoop 3.3.6, cài theo Phụ lục Lab 1. Hai job MapReduce phục vụ
chức năng của hệ thống và một job đo kết quả dự đoán, cả ba đều chạy thật trên
Hadoop ở chế độ Standalone bằng công cụ Hadoop Streaming.

Kiểm tra Hadoop đã sẵn sàng:

    hadoop version

phải in ra Hadoop 3.3.6.


================================================================
2. CÀI ĐẶT
================================================================
2.1 Hadoop

Theo Phụ lục Lab 1, tóm tắt:
    - Cài JDK 11 vào đường dẫn không có khoảng trắng, ví dụ C:\Java\jdk-11
    - Giải nén Hadoop 3.3.6 vào C:\hadoop-3.3.6
    - Đặt biến môi trường JAVA_HOME, HADOOP_HOME; thêm %JAVA_HOME%\bin,
      %HADOOP_HOME%\bin, %HADOOP_HOME%\sbin vào Path
    - Sửa etc\hadoop\hadoop-env.cmd: set JAVA_HOME=C:\Java\jdk-11
    - Chép winutils.exe và hadoop.dll vào %HADOOP_HOME%\bin

Nếu đặt Hadoop ở đường dẫn khác C:\hadoop-3.3.6 thì sửa hai dòng HADOOP và
STREAMING_JAR trong config.py.

2.2 Python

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
khử trùng lặp, ghi vào MongoDB, đánh index cho 9 trường dùng để lọc, rồi xuất
dữ liệu ra hadoop/patients.csv làm đầu vào cho Hadoop. Kết quả:

    Đọc 100000 dòng, khử trùng lặp còn 96146
    Đã nạp 96146 bệnh nhân vào diabetes.patients, trong đó 8482 ca mắc (8.82%)
    Đã đánh index cho 9 trường dùng để lọc
    Đã xuất 96146 bản ghi ra ...\hadoop\patients.csv làm dữ liệu vào cho Hadoop

Bước 2 chạy job thống kê trên Hadoop, chỉ chạy lại khi dữ liệu thay đổi. Dòng
đầu in ra nguyên câu lệnh Hadoop đang chạy, sau đó là nhật ký của Hadoop, rồi:

    InputFormat: Hadoop đọc 96146 bệnh nhân từ ...\hadoop\patients.csv
    map: phát ra 769168 cặp (khóa, giá trị)
    sort: gom về 27 khóa
    OutputFormat: ...\hadoop\ket_qua_job1, nạp 27 dòng vào diabetes.thong_ke

sau đó in bảng tỷ lệ mắc theo từng nhóm chỉ số. Hai số 96146 và 769168 đọc từ
bộ đếm Map input records và Map output records của chính Hadoop.

Bước 3 mở giao diện tại http://localhost:8501

Lệnh phụ, không dùng khi demo:

    python job2.py      chạy phần đánh giá chức năng dự đoán, in ma trận nhầm
                        lẫn và bốn độ đo. Mất khoảng một phút vì chấm 1.000 hồ
                        sơ trong một job Hadoop.


================================================================
4. LỆNH HADOOP CHẠY TAY
================================================================
Ba job đều gọi Hadoop qua chay_hadoop.py. Muốn gõ thẳng câu lệnh Hadoop thay vì
chạy script thì mở PowerShell tại thư mục mã nguồn và làm theo ba bước sau.

Bước 1, xóa thư mục kết quả cũ vì Hadoop từ chối ghi đè:

    Remove-Item -Recurse -Force hadoop\ket_qua_job1

Bước 2, chạy job. Gõ trên một dòng:

    hadoop jar C:\hadoop-3.3.6\share\hadoop\tools\lib\hadoop-streaming-3.3.6.jar -mapper "python C:/y4s3/big_data/diabetes-prediction/map_job1.py" -reducer "python C:/y4s3/big_data/diabetes-prediction/reduce_job1.py" -input C:/y4s3/big_data/diabetes-prediction/hadoop/patients.csv -output C:/y4s3/big_data/diabetes-prediction/hadoop/ket_qua_job1 -numReduceTasks 1

Bước 3, xem kết quả:

    Get-Content hadoop\ket_qua_job1\part-00000

Ra 27 dòng. Chạy tiếp python job1.py để nạp 27 dòng đó vào MongoDB cho giao diện
đọc. Nhật ký Hadoop in ra ở bước 2 chứa các dòng number of splits, Map input
records, Map output records, Reduce input groups, Reduce output records; đây là
nguồn của các con số nêu trong báo cáo.

Job 2 - Dự đoán: cần file hadoop\tham_so.json mô tả người cần dự đoán, do
app.py ghi ra khi bấm nút, nên job này chạy tay ít có ý nghĩa. Lệnh tương tự,
thay map_job1.py và reduce_job1.py bằng map_job2.py và reduce_job2.py, đổi
-output thành hadoop/ket_qua_job2.

Lưu ý về đường dẫn:
    - Dùng dấu gạch xuôi. Hadoop hiểu dấu gạch ngược trong tên chương trình là
      ký tự đặc biệt, ví dụ \r thành ký tự xuống dòng làm hỏng đường dẫn.
    - Phải là đường dẫn tuyệt đối. Mapper và reducer chạy ở thư mục làm việc
      riêng của Hadoop chứ không phải thư mục mã nguồn.
    - Thay C:/y4s3/big_data/diabetes-prediction bằng đường dẫn thật của máy
      đang chạy. Câu lệnh đúng cho máy đó được in ở dòng đầu khi chạy
      python job1.py, chép từ đó là chắc nhất.


================================================================
5. SỬ DỤNG GIAO DIỆN
================================================================
Tab Thống kê
    Tám bảng, mỗi chỉ số một bảng kèm biểu đồ cột tỷ lệ mắc. Dữ liệu đọc từ
    collection thong_ke mà job1.py đã ghi sẵn.

Tab Tìm kiếm, lọc
    Đặt điều kiện trên từng chỉ số bằng ô chọn và thanh trượt. Hệ thống hiển thị
    tổng số bệnh nhân khớp điều kiện và liệt kê tối đa 200 dòng đầu.

Tab Dự đoán
    Nhập tám chỉ số của một người rồi bấm nút Dự đoán. Mỗi lần bấm là một job
    Hadoop chạy trên toàn bộ dữ liệu, mất khoảng 7 giây. Hệ thống trả về nhãn dự
    đoán, số phiếu mắc trên 5, kèm bảng 5 bệnh nhân gần nhất và chỉ số của họ.


================================================================
6. DỮ LIỆU TEST
================================================================
6.1 Tab Dự đoán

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

6.2 Tab Tìm kiếm, lọc
    Giới tính = Male, Tuổi từ 60 đến 100, Chẩn đoán = Mắc (1)
    Kết quả: 2.326 bệnh nhân.

6.3 Kết quả chạy python job2.py
    Train 67.303 / Test 28.843, chấm trên 1.000 hồ sơ.
    TP = 53, FN = 29, FP = 5, TN = 913.
    Accuracy 96,60% - Precision 91,38% - Recall 64,63% - F1 75,71%.
    Mốc đoán tất cả đều khỏe: accuracy 91,80%, recall 0%.

    Các số trên tái lập được vì hạt giống ngẫu nhiên cố định (SEED = 42).


================================================================
7. CẤU TRÚC MÃ NGUỒN
================================================================
Mỗi job MapReduce gồm một chương trình map và một chương trình reduce, đều đọc
stdin ghi stdout. Hadoop khởi động chúng như tiến trình con của map task và
reduce task, đồng thời lo InputFormat, chia split, shuffle, sort, OutputFormat.

    config.py         Đường dẫn CSV và Hadoop, kết nối MongoDB, ngưỡng phân
                      nhóm chỉ số, tham số của job dự đoán.

    chay_hadoop.py    Gọi lệnh hadoop jar rồi đọc file kết quả. Dùng chung cho
                      cả ba job nên câu lệnh Hadoop chỉ nằm một chỗ.

    load_mongo.py     Nạp CSV vào MongoDB, khử trùng lặp, đánh index, xuất dữ
                      liệu ra hadoop/patients.csv cho Hadoop đọc.

    map_job1.py       Job 1 - Thống kê.
    reduce_job1.py    map    mỗi bệnh nhân phát ra 8 cặp (khóa, nhãn)
    job1.py           reduce mỗi khóa thành số người, số mắc, tỷ lệ mắc
                      job1.py chạy job rồi nạp 27 dòng vào collection thong_ke

    map_job2.py       Job 2 - Dự đoán bằng k láng giềng gần nhất, k = 5.
    reduce_job2.py    map    mỗi bệnh nhân -> (khoảng cách tới người cần dự
    job2.py                  đoán, hồ sơ), khoảng cách làm khóa để Hadoop sort
                      reduce lấy 5 dòng đầu rồi theo nhãn chiếm đa số
                      job2.py chuẩn bị tham số, chạy job, đọc kết quả về

    map_danh_gia.py   Phép đo chất lượng dự đoán, chạy một lần lấy số cho báo
    reduce_danh_gia.py cáo, không phục vụ chức năng nào của giao diện.
                      map    mỗi hồ sơ test -> nhãn dự đoán cho hồ sơ đó
                      reduce cộng dồn thành ma trận nhầm lẫn và bốn độ đo

    app.py            Giao diện Streamlit ba tab.

    eda.ipynb         Notebook khảo sát dữ liệu thô ở bước tiền xử lý.

    data/             Bộ dữ liệu gốc, 100.000 bản ghi, nguồn Kaggle
                      (tác giả Mohammed Mustafa).

    hadoop/           Thư mục làm việc của Hadoop, sinh ra khi chạy: dữ liệu
                      đầu vào và các thư mục kết quả part-00000.
