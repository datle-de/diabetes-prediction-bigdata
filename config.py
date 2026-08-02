import sys

# Cua so lenh tren Windows mac dinh khong in duoc tieng Viet co dau
sys.stdout.reconfigure(encoding="utf-8")

CSV_PATH = "data/diabetes_prediction_dataset.csv"

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "diabetes"
COLL_NAME = "patients"
COLL_THONG_KE = "thong_ke"

# nguon tung nguong: private/kien_truc.txt muc 2.4
#   Tuoi     - ADA/CDC Diabetes Risk Test
#   HbA1c    - ADA Standards of Care in Diabetes
#   Glucose  - ADA Standards of Care in Diabetes (fasting plasma glucose)
#   BMI      - WHO obesity classification
NGUONG_TUOI = (40, 50, 60)
NGUONG_HBA1C = (5.7, 6.5)
NGUONG_GLUCOSE = (100, 126)
NGUONG_BMI = (18.5, 25, 30)
