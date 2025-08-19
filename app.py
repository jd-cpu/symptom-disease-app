import streamlit as st
import pandas as pd

# 데이터 불러오기
@st.cache_data
def load_data():
    return pd.read_excel("disease_data.xlsx")

df = load_data()

st.title("🩺 질환 중심 증상 검색기")

# 모든 증상 모으기
all_symptoms = set()
for col in ["주증상", "관련 가능 증상", "드문 증상"]:
    df[col] = df[col].fillna("")
    for symptoms in df[col]:
        if symptoms:
            all_symptoms.update([s.strip() for s in str(symptoms).split(",")])

# 증상 선택
selected_symptoms = st.multiselect("증상 선택", sorted(all_symptoms))

# 검색
if st.button("질환 검색하기"):
    if not selected_symptoms:
        st.warning("증상을 하나 이상 선택하세요.")
    else:
        results = []
        for _, row in df.iterrows():
            # 이 질환의 모든 증상 집합
            disease_symptoms = set()
            for col in ["주증상", "관련 가능 증상", "드문 증상"]:
                disease_symptoms.update([s.strip() for s in str(row[col]).split(",") if s.strip()])
            
            # 선택한 증상이 모두 포함되면 매칭
            if all(symptom in disease_symptoms for symptom in selected_symptoms):
                results.append(row)

        if not results:
            st.error("해당 증상에 맞는 질환이 없습니다.")
        else:
            st.subheader("🔍 검색 결과")
            res_df = pd.DataFrame(results)

            for _, row in res_df.iterrows():
                disease = row["질환명"]
                category = row["질환 카테고리"]

                # 분류 태그 (주증상 > 관련 가능 > 드묾)
                if any(sym in str(row["주증상"]).split(",") for sym in selected_symptoms):
                    tag = "주증상"
                elif any(sym in str(row["관련 가능 증상"]).split(",") for sym in selected_symptoms):
                    tag = "관련 가능"
                else:
                    tag = "드묾"

                if st.button(f"{disease} ({category}) - {tag}", key=disease):
                    st.info(f"""
                    **{disease} ({category})**
                    \n설명: {row['설명']}
                    \n치료: {row['치료']}
                    """)
