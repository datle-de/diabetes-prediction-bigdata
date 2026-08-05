import os
import sys

# Cua so lenh tren Windows mac dinh khong in duoc tieng Viet co dau
sys.stdout.reconfigure(encoding="utf-8")

# Thu muc dat project. Mapper va reducer chay o thu muc lam viec rieng cua
# Hadoop nen moi duong dan deu tinh tu day. Dung dau gach xuoi vi Hadoop hieu
# dau gach nguoc trong ten chuong trinh la ky tu dac biet (\r, \n...).
GOC = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")

CSV_PATH = GOC + "/data/diabetes_prediction_dataset.csv"

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "diabetes"
COLL_NAME = "patients"
COLL_THONG_KE = "thong_ke"

# Hadoop 3.3.6 cai theo phu luc Lab 1
HADOOP = r"C:\hadoop-3.3.6\bin\hadoop.cmd"
STREAMING_JAR = r"C:\hadoop-3.3.6\share\hadoop\tools\lib\hadoop-streaming-3.3.6.jar"

# Thu muc lam viec cua Hadoop: file dau vao va cac thu muc ket qua
THU_MUC_HADOOP = GOC + "/hadoop"
FILE_INPUT = THU_MUC_HADOOP + "/patients.csv"
FILE_TRAIN = THU_MUC_HADOOP + "/train.csv"
FILE_TEST = THU_MUC_HADOOP + "/test.csv"
FILE_THAM_SO = THU_MUC_HADOOP + "/tham_so.json"
RA_JOB1 = THU_MUC_HADOOP + "/ket_qua_job1"
RA_JOB2 = THU_MUC_HADOOP + "/ket_qua_job2"
RA_DANH_GIA = THU_MUC_HADOOP + "/ket_qua_danh_gia"

# Thu tu cot cua file input Hadoop, dung chung cho ca ba job
COT = ("gender", "age", "hypertension", "heart_disease", "smoking_history",
       "bmi", "HbA1c_level", "blood_glucose_level", "diabetes")

# Cac gia tri co trong hai truong phan loai. Job 1 lay lam nhom thong ke,
# Job 2 lay lam cot one-hot, giao dien lay lam danh sach chon.
GIOI = ("Female", "Male", "Other")
HUT = ("No Info", "current", "ever", "former", "never", "not current")

# nguon tung nguong: private/kien_truc.txt muc 2.4
#   Tuoi     - ADA/CDC Diabetes Risk Test
#   HbA1c    - ADA Standards of Care in Diabetes
#   Glucose  - ADA Standards of Care in Diabetes (fasting plasma glucose)
#   BMI      - WHO obesity classification
NGUONG_TUOI = (40, 50, 60)
NGUONG_HBA1C = (5.7, 6.5)
NGUONG_GLUCOSE = (100, 126)
NGUONG_BMI = (18.5, 25, 30)

BUCKETS = {
    "Tuổi":         ["<40", "40-49", "50-59", ">=60"],
    "HbA1c":        ["<5.7", "5.7-6.4", ">=6.5"],
    "Đường huyết":  ["<100", "100-125", ">=126"],
    "BMI":          ["<18.5", "18.5-24.9", "25-29.9", ">=30"],
    "Cao huyết áp": ["Không", "Có"],
    "Bệnh tim":     ["Không", "Có"],
    "Giới tính":    list(GIOI),
    "Hút thuốc":    list(HUT),
}

# Tham so cua Job 2
K = 5                 # so lang gieng gan nhat
NGUONG = 0.5          # tu bao nhieu phieu tro len thi ket luan la mac
SEED = 42
TY_LE_TEST = 0.3      # tach train/test 70-30
SO_MAU_TEST = 1000    # so ho so cham diem, lay ngau nhien tu tap test

# Dac trung do khoang cach cua Job 2, dung ca 8 truong cua du lieu:
# so thi chuan hoa, chu thi one-hot theo GIOI va HUT, bien 0/1 giu nguyen
SO = ("age", "bmi", "HbA1c_level", "blood_glucose_level")
NHI_PHAN = ("hypertension", "heart_disease")
