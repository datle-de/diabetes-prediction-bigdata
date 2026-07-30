import pandas as pd
import streamlit as st

import job1
import job2
import job3

GIOI_FULL = ["Female", "Male", "Other"]
HUT_FULL = ["No Info", "current", "ever", "former", "never", "not current"]

st.set_page_config(page_title="Dự đoán nguy cơ tiểu đường", layout="wide")


# Doc Mongo mot lan, dung chung cho ca ba job
@st.cache_data
def doc_patients():
    return job1.doc_input()


# cache de khong chay lai Job 1 moi lan doi tab
@st.cache_data
def thong_ke_job1():
    return job1.chay_pipeline(doc_patients())


# chuan hoa va chia split mot lan cho Job 2. Khac luc danh gia o cho day dung
# toan bo du lieu, khong tach train/test: phuc vu thi dung het du lieu dang co
@st.cache_data
def chuan_bi_job2():
    return job2.chuan_bi(doc_patients())


def tab_thong_ke():
    st.header("Thống kê tỷ lệ mắc theo từng chỉ số")
    st.caption("Tính bằng Job 1: map phát ra (chỉ số, nhóm) cho mỗi bản ghi, combine gom "
               "cục bộ trong từng map task, partition chia khóa về các reduce task, "
               "reduce tính tỷ lệ mắc.")
    ket_qua = thong_ke_job1()

    for chi_so, cac_nhom in job1.BUCKETS.items():
        bang = []
        for ten_nhom in cac_nhom:
            r = ket_qua.get((chi_so, ten_nhom))
            if not r:
                continue
            n, mac, ty_le = r
            bang.append({
                "Nhóm": ten_nhom,
                "Số người": n,
                "Số mắc": mac,
                "Tỷ lệ mắc (%)": round(ty_le, 2),
            })
        df = pd.DataFrame(bang)
        st.subheader(chi_so)
        col1, col2 = st.columns(2)
        col1.dataframe(df, hide_index=True)
        col2.bar_chart(df.set_index("Nhóm")["Tỷ lệ mắc (%)"])


def tab_tim_kiem():
    st.header("Tìm kiếm, lọc bệnh nhân theo từng chỉ số")
    st.caption("Lọc bằng Job 3: map giữ lại bản ghi thỏa điều kiện, reduce gộp thành "
               "danh sách kèm số lượng. Cột Chẩn đoán là nhãn có sẵn trong dữ liệu, "
               "khác với tab Dự đoán là suy luận cho một người mới.")

    c1, c2, c3 = st.columns(3)
    gioi = c1.multiselect("Giới tính", GIOI_FULL)
    hut = c1.multiselect("Tiền sử hút thuốc", HUT_FULL)
    nhan = c1.selectbox("Chẩn đoán", ["Tất cả", "Mắc (1)", "Không mắc (0)"])

    tuoi = c2.slider("Tuổi", 0.0, 100.0, (0.0, 100.0))
    bmi = c2.slider("BMI", 10.0, 60.0, (10.0, 60.0))

    hba1c = c3.slider("HbA1c", 3.0, 9.0, (3.0, 9.0))
    glucose = c3.slider("Đường huyết", 80, 300, (80, 300))
    cao_ha = c3.selectbox("Cao huyết áp", ["Tất cả", "Có", "Không"])
    benh_tim = c3.selectbox("Bệnh tim", ["Tất cả", "Có", "Không"])

    dk = dict(
        job3.DIEU_KIEN_RONG,
        tuoi=tuoi, bmi=bmi, hba1c=hba1c, glucose=glucose,
        gioi=gioi, hut=hut,
        nhan=None if nhan == "Tất cả" else (1 if nhan.startswith("Mắc") else 0),
        cao_ha=None if cao_ha == "Tất cả" else (1 if cao_ha == "Có" else 0),
        benh_tim=None if benh_tim == "Tất cả" else (1 if benh_tim == "Có" else 0),
    )

    tong, ket_qua = job3.chay_job(dk, doc_patients())
    st.write(f"Tìm thấy {tong} bệnh nhân. Hiển thị tối đa 200 dòng đầu.")
    if ket_qua:
        st.dataframe(pd.DataFrame(ket_qua[:200]), hide_index=True)


def tab_du_doan():
    st.header("Dự đoán nguy cơ tiểu đường cho một người")
    st.caption(f"Dự đoán bằng Job 2: map tính khoảng cách từ người này tới từng bệnh "
               f"nhân trong dữ liệu, combine giữ {job2.K} người gần nhất trong mỗi map "
               f"task, reduce chọn {job2.K} gần nhất toàn tập rồi lấy nhãn chiếm đa số.")
    splits, mean, std = chuan_bi_job2()

    c1, c2 = st.columns(2)
    gioi = c1.selectbox("Giới tính", GIOI_FULL)
    tuoi = c1.number_input("Tuổi", 0.0, 120.0, 40.0, step=1.0)
    bmi = c1.number_input("BMI", 10.0, 60.0, 27.0, step=0.1)
    cao_ha = c1.checkbox("Có cao huyết áp")

    hut = c2.selectbox("Tiền sử hút thuốc", HUT_FULL)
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
        # dung chinh ham vector() cua job2.py -> ma hoa y het luc danh gia
        p, lang_gieng = job2.du_doan(job2.vector(doc, mean, std), splits)
        nhan = "MẮC" if p >= job2.NGUONG else "KHÔNG MẮC"

        so_mac = round(p * job2.K)
        st.metric("Số người mắc trong nhóm láng giềng", f"{so_mac}/{job2.K}")
        if p >= job2.NGUONG:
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
        st.subheader(f"{job2.K} bệnh nhân gần nhất trong dữ liệu")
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
