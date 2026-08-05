import pandas as pd
import streamlit as st
from pymongo import MongoClient

import job2
from config import (MONGO_URI, DB_NAME, COLL_NAME, COLL_THONG_KE, BUCKETS,
                    GIOI, HUT, K, NGUONG)

# ten dieu kien tren giao dien -> ten truong trong MongoDB
KHOANG = {
    "tuoi": "age",
    "bmi": "bmi",
    "hba1c": "HbA1c_level",
    "glucose": "blood_glucose_level",
}

st.set_page_config(page_title="Dự đoán nguy cơ tiểu đường", layout="wide")


@st.cache_resource
def ket_noi():
    return MongoClient(MONGO_URI)[DB_NAME]


@st.cache_data
def doc_thong_ke():
    return list(ket_noi()[COLL_THONG_KE].find({}, {"_id": 0}).sort("thu_tu", 1))


@st.cache_data
def tham_so_chuan_hoa():
    return job2.thong_ke_chuan_hoa(job2.doc_input())


# gioi han va sap xep cac dieu kien tren giao dien thanh mot truy van MongoDB
def tao_truy_van(gioi, hut, nhan, tuoi, bmi, hba1c, glucose, cao_ha, benh_tim):
    khoang = {"tuoi": tuoi, "bmi": bmi, "hba1c": hba1c, "glucose": glucose}
    q = {}
    for ten, truong in KHOANG.items():
        dau, cuoi = khoang[ten]
        q[truong] = {"$gte": dau, "$lte": cuoi}
    if gioi:
        q["gender"] = {"$in": gioi}
    if hut:
        q["smoking_history"] = {"$in": hut}
    for truong, gia_tri in (("diabetes", nhan), ("hypertension", cao_ha),
                            ("heart_disease", benh_tim)):
        if gia_tri is not None:
            q[truong] = gia_tri
    return q


# tu 27 dong thong_ke suy ra tong so benh nhan va ty le mac chung, khong can tinh lai tu dau
def tinh_tong_quan(dong):
    # moi chi so deu phu het benh nhan, lay chi so dau de cong ra tong
    chi_so_dau = dong[0]["chi_so"]
    nhom_dau = [d for d in dong if d["chi_so"] == chi_so_dau]
    tong_nguoi = sum(d["so_nguoi"] for d in nhom_dau)
    tong_mac = sum(d["so_mac"] for d in nhom_dau)
    return tong_nguoi, tong_mac


def tab_thong_ke():
    st.header("Thống kê tỷ lệ mắc theo từng chỉ số")
    st.caption("Kết quả của job MapReduce thống kê chạy trên Hadoop: map phát ra cặp "
               "(chỉ số, nhóm) cho từng bệnh nhân, reduce cộng dồn thành số người và số "
               "ca mắc của mỗi nhóm. Job chạy theo lô bằng lệnh python job1.py và ghi "
               "kết quả vào MongoDB.")

    dong = doc_thong_ke()
    if not dong:
        st.warning("Chưa có kết quả thống kê. Chạy lệnh: python job1.py")
        return

    tong_nguoi, tong_mac = tinh_tong_quan(dong)
    c1, c2 = st.columns(2)
    c1.metric("Tổng số bệnh nhân", f"{tong_nguoi:,}".replace(",", "."))
    c2.metric("Tỷ lệ mắc chung", f"{100 * tong_mac / tong_nguoi:.2f}%")

    for chi_so in BUCKETS:
        bang = [{"Nhóm": d["nhom"], "Số người": d["so_nguoi"], "Số mắc": d["so_mac"],
                 "Tỷ lệ mắc (%)": round(d["ty_le"], 2)}
                for d in dong if d["chi_so"] == chi_so]
        if not bang:
            continue
        df = pd.DataFrame(bang)
        st.subheader(chi_so)
        col1, col2 = st.columns(2)
        col1.dataframe(df, hide_index=True)
        # sort=False de cot giu dung thu tu nhom, khong bi sap theo chu cai
        col2.bar_chart(df.set_index("Nhóm")["Tỷ lệ mắc (%)"], sort=False)


def tab_tim_kiem():
    st.header("Tìm kiếm, lọc bệnh nhân theo từng chỉ số")
    st.caption("Tra cứu trực tiếp trên MongoDB: các ô bên dưới được ghép thành một truy "
               "vấn, các trường dùng để lọc đều đã đánh index. Cột Chẩn đoán là nhãn có "
               "sẵn trong dữ liệu, khác với tab Dự đoán là suy luận cho một người mới.")

    c1, c2, c3 = st.columns(3)
    gioi = c1.multiselect("Giới tính", GIOI)
    hut = c1.multiselect("Tiền sử hút thuốc", HUT)
    nhan = c1.selectbox("Chẩn đoán", ["Tất cả", "Mắc (1)", "Không mắc (0)"])

    tuoi = c2.slider("Tuổi", 0.0, 100.0, (0.0, 100.0))
    bmi = c2.slider("BMI", 10.0, 60.0, (10.0, 60.0))

    hba1c = c3.slider("HbA1c", 3.0, 9.0, (3.0, 9.0))
    glucose = c3.slider("Đường huyết", 80, 300, (80, 300))
    cao_ha = c3.selectbox("Cao huyết áp", ["Tất cả", "Có", "Không"])
    benh_tim = c3.selectbox("Bệnh tim", ["Tất cả", "Có", "Không"])

    q = tao_truy_van(
        gioi, hut,
        None if nhan == "Tất cả" else (1 if nhan.startswith("Mắc") else 0),
        tuoi, bmi, hba1c, glucose,
        None if cao_ha == "Tất cả" else (1 if cao_ha == "Có" else 0),
        None if benh_tim == "Tất cả" else (1 if benh_tim == "Có" else 0),
    )

    coll = ket_noi()[COLL_NAME]
    tong = coll.count_documents(q)
    ket_qua = list(coll.find(q, {"_id": 0}).limit(200))
    st.write(f"Tìm thấy {tong} bệnh nhân. Hiển thị tối đa 200 dòng đầu.")
    if ket_qua:
        st.dataframe(pd.DataFrame(ket_qua), hide_index=True)


def tab_du_doan():
    st.header("Dự đoán nguy cơ tiểu đường cho một người")
    st.caption(f"Mỗi lần bấm nút là một job MapReduce chạy trên Hadoop: map tính khoảng "
               f"cách từ người này tới từng bệnh nhân trong dữ liệu, Hadoop sắp xếp theo "
               f"khoảng cách, reduce lấy {K} người gần nhất rồi theo nhãn chiếm đa số.")
    mean, std = tham_so_chuan_hoa()

    c1, c2 = st.columns(2)
    gioi = c1.selectbox("Giới tính", GIOI)
    tuoi = c1.number_input("Tuổi", 0.0, 120.0, 40.0, step=1.0)
    bmi = c1.number_input("BMI", 10.0, 60.0, 27.0, step=0.1)
    cao_ha = c1.checkbox("Có cao huyết áp")

    hut = c2.selectbox("Tiền sử hút thuốc", HUT)
    hba1c = c2.number_input("HbA1c", 3.0, 15.0, 5.5, step=0.1)
    glucose = c2.number_input("Đường huyết", 50, 400, 130, step=1)
    benh_tim = c2.checkbox("Có bệnh tim")

    if st.button("Dự đoán"):
        doc = {
            "gender": gioi,
            "age": tuoi,
            "bmi": bmi,
            "smoking_history": hut,
            "HbA1c_level": hba1c,
            "blood_glucose_level": glucose,
            "hypertension": 1 if cao_ha else 0,
            "heart_disease": 1 if benh_tim else 0,
        }
        # dung chinh ham vector() cua mapper -> ma hoa y het luc danh gia
        with st.spinner("Đang chạy job MapReduce trên Hadoop..."):
            p, lang_gieng = job2.du_doan(job2.vector(doc, mean, std), mean, std)
        nhan = "MẮC" if p >= NGUONG else "KHÔNG MẮC"

        so_mac = round(p * K)
        st.metric("Số người mắc trong nhóm láng giềng", f"{so_mac}/{K}")
        if p >= NGUONG:
            st.error(f"Dự đoán: {nhan}")
        else:
            st.success(f"Dự đoán: {nhan}")

        bang = []
        for d, hs in lang_gieng:
            bang.append({
                "Khoảng cách": round(d, 3),
                "Giới tính": hs["gender"],
                "Tuổi": hs["age"],
                "BMI": hs["bmi"],
                "Hút thuốc": hs["smoking_history"],
                "HbA1c": hs["HbA1c_level"],
                "Đường huyết": hs["blood_glucose_level"],
                "Cao huyết áp": hs["hypertension"],
                "Bệnh tim": hs["heart_disease"],
                "Chẩn đoán": hs["diabetes"],
            })
        st.subheader(f"{K} bệnh nhân gần nhất trong dữ liệu")
        st.caption("Nhãn dự đoán chính là nhãn chiếm đa số trong cột Chẩn đoán.")
        st.dataframe(pd.DataFrame(bang), hide_index=True)


st.title("Hệ thống dự đoán nguy cơ tiểu đường")
t1, t2, t3 = st.tabs(["Thống kê", "Tìm kiếm, lọc", "Dự đoán"])
with t1:
    tab_thong_ke()
with t2:
    tab_tim_kiem()
with t3:
    tab_du_doan()
