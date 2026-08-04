import sys

from config import (COT, BUCKETS, NGUONG_TUOI, NGUONG_HBA1C, NGUONG_GLUCOSE,
                    NGUONG_BMI)

sys.stdin.reconfigure(encoding="utf-8")
sys.stdout.reconfigure(encoding="utf-8")


# len(nguong) = len(nhan) - 1 (vd 3 nguong tuoi -> 4 nhom tuoi)
def nhom(gia_tri, nguong, nhan):
    for t, n in zip(nguong, nhan):
        if gia_tri < t:
            return n
    return nhan[-1]


# map: mot benh nhan -> 8 cap (khoa "chi so|nhom", nhan mac benh)
# Mot nguoi cung luc thuoc mot nhom tuoi, mot nhom HbA1c, mot nhom duong huyet,
# mot nhom BMI va bon nhom phan loai. Moi cap gop vao mot dong cua bang ket qua.
def map_fn(doc):
    y = doc["diabetes"]
    return [
        ("Tuổi|" + nhom(float(doc["age"]), NGUONG_TUOI, BUCKETS["Tuổi"]), y),
        ("HbA1c|" + nhom(float(doc["HbA1c_level"]), NGUONG_HBA1C,
                         BUCKETS["HbA1c"]), y),
        ("Đường huyết|" + nhom(float(doc["blood_glucose_level"]), NGUONG_GLUCOSE,
                               BUCKETS["Đường huyết"]), y),
        ("BMI|" + nhom(float(doc["bmi"]), NGUONG_BMI, BUCKETS["BMI"]), y),
        ("Cao huyết áp|" + ("Có" if doc["hypertension"] == "1" else "Không"), y),
        ("Bệnh tim|" + ("Có" if doc["heart_disease"] == "1" else "Không"), y),
        ("Giới tính|" + doc["gender"], y),
        ("Hút thuốc|" + doc["smoking_history"], y),
    ]


# Hadoop dua tung dong cua file dau vao qua stdin, va gom cac cap phat ra o day
# theo khoa (phan truoc dau tab) truoc khi chuyen sang reduce.
for dong in sys.stdin:
    doc = dict(zip(COT, dong.rstrip("\n").split(",")))
    for khoa, nhan in map_fn(doc):
        print(khoa + "\t" + nhan)
