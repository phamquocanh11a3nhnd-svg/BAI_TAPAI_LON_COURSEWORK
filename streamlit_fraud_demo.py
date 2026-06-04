import re
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler

try:
    import plotly.express as px
except Exception:
    px = None

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Dữ liệu thô CSV"
AUDIT_FILE = DATA_DIR / "financial_audit_dataset.csv"
ANOMALY_FILE = DATA_DIR / "Financial Statement Anomaly Dataset.csv"


def load_csv(path, **kwargs):
    try:
        return pd.read_csv(path, **kwargs)
    except Exception:
        return pd.DataFrame()


def extract_dollar_values(text):
    if pd.isna(text):
        return []
    return [float(m.replace(',', '')) for m in re.findall(r"\$([0-9,]+(?:\.[0-9]+)?)", str(text))]


def prepare_audit_summary(df):
    df = df.copy()
    if 'Text_Content' in df.columns:
        df['Extracted_Amounts'] = df['Text_Content'].apply(extract_dollar_values)
        df['Amount_Count'] = df['Extracted_Amounts'].apply(len)
        df['Amount_Total'] = df['Extracted_Amounts'].apply(lambda x: sum(x) if x else np.nan)
    else:
        df['Extracted_Amounts'] = [[] for _ in range(len(df))]
        df['Amount_Count'] = 0
        df['Amount_Total'] = np.nan
    # ensure numeric Amount exists
    if 'Amount' in df.columns:
        df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
    else:
        df['Amount'] = np.nan
    return df


def compact_model_train(X, y, n_estimators=100):
    if X.shape[1] < 1 or len(np.unique(y)) < 2:
        return None
    X = X.fillna(0)
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)
    Xtr, Xte, ytr, yte = train_test_split(Xs, y, test_size=0.2, random_state=42, stratify=y)
    m = RandomForestClassifier(n_estimators=n_estimators, random_state=42)
    m.fit(Xtr, ytr)
    ypred = m.predict(Xte)
    return {'model': m, 'scaler': scaler, 'accuracy': accuracy_score(yte, ypred), 'confusion': confusion_matrix(yte, ypred), 'report': classification_report(yte, ypred, output_dict=True, zero_division=0)}


def build_fraud_model(df):
    if df.empty or 'Financial_Status' not in df.columns:
        return None
    clean = df.select_dtypes(include=['number']).copy()
    labels = df['Financial_Status'].astype(str)
    le = LabelEncoder().fit(labels)
    y = le.transform(labels)
    trained = compact_model_train(clean, y)
    if trained is None:
        return None
    trained.update({'encoder': le, 'labels': le.classes_, 'feature_names': list(clean.columns)})
    return trained


def build_audit_anomaly_model(df):
    if df.empty:
        return None
    summary = prepare_audit_summary(df.copy())
    feature_names = ['Amount', 'Amount_Count', 'Amount_Total']
    encoder = None
    if 'Document_Type' in summary.columns:
        encoder = LabelEncoder().fit(summary['Document_Type'].astype(str))
        summary['Document_Type_Code'] = encoder.transform(summary['Document_Type'].astype(str))
        feature_names.append('Document_Type_Code')
    if 'Anomaly_Label' not in summary.columns:
        return None
    y = summary['Anomaly_Label'].astype(int)
    X = summary[feature_names]
    trained = compact_model_train(X, y)
    if trained is None:
        return None
    trained.update({'encoder': encoder, 'feature_names': feature_names, 'summary': summary})
    return trained


def predict_audit_anomaly(model_info, document_type, amount, text_content):
    if not model_info:
        return None, None
    extracted = extract_dollar_values(text_content)
    row = {'Amount': float(amount or 0), 'Amount_Count': len(extracted), 'Amount_Total': sum(extracted) if extracted else 0}
    if model_info.get('encoder') is not None:
        try:
            row['Document_Type_Code'] = int(model_info['encoder'].transform([str(document_type)])[0])
        except Exception:
            row['Document_Type_Code'] = 0
    X = pd.DataFrame([row])[model_info['feature_names']].fillna(0)
    Xs = model_info['scaler'].transform(X)
    pred = int(model_info['model'].predict(Xs)[0])
    prob = float(model_info['model'].predict_proba(Xs)[0].max()) if hasattr(model_info['model'], 'predict_proba') else None
    return pred, prob


def show_fig(fig, key=None):
    if px is not None and fig is not None:
        st.plotly_chart(fig, use_container_width=True, key=key)
    elif fig is not None:
        try:
            st.pyplot(fig)
        except Exception:
            st.write('Không thể hiển thị biểu đồ')


def main():
    st.set_page_config(page_title='Demo Phát hiện gian lận', layout='wide')
    st.title('Demo Phát hiện gian lận')
    st.markdown('Demo Streamlit phân tích bộ dữ liệu kiểm toán và tài chính. Bộ dữ liệu: financial_audit_dataset.csv, Financial Statement Anomaly Dataset.csv')

    audit_df = load_csv(AUDIT_FILE, dtype={'Document_ID': str})
    anomaly_df = load_csv(ANOMALY_FILE)

    st.sidebar.header('Tùy chọn dữ liệu')
    dataset_choice = st.sidebar.radio('Chọn bộ dữ liệu để khám phá', ('Bộ dữ liệu kiểm toán', 'Bộ dữ liệu tài chính'))
    st.sidebar.markdown('---')
    if dataset_choice == 'Bộ dữ liệu kiểm toán':
        doc_types = ['Tất cả'] + (audit_df['Document_Type'].dropna().unique().tolist() if 'Document_Type' in audit_df.columns else [])
        selected_doc_type = st.sidebar.selectbox('Chọn loại chứng từ', doc_types)
        selected_anomaly = st.sidebar.selectbox('Chọn nhãn bất thường', ['Tất cả', 0, 1])
    else:
        statuses = ['Tất cả'] + (anomaly_df['Financial_Status'].dropna().unique().tolist() if 'Financial_Status' in anomaly_df.columns else [])
        selected_status = st.sidebar.selectbox('Chọn trạng thái tài chính', statuses)

    st.sidebar.markdown('---')
    st.sidebar.subheader('Nút huấn luyện thông minh')
    retrain_audit = st.sidebar.button('Huấn luyện lại mô hình kiểm toán', key='retrain_audit')
    retrain_financial = st.sidebar.button('Huấn luyện lại mô hình tài chính', key='retrain_financial')

    tabs = st.tabs(['Tổng quan', 'So sánh', 'Kiểm toán', 'Tài chính', 'Mô hình'])

    anomaly_model = build_audit_anomaly_model(audit_df)
    financial_model = build_fraud_model(anomaly_df)
    if retrain_audit:
        anomaly_model = build_audit_anomaly_model(audit_df)
        st.sidebar.success('Đã huấn luyện lại mô hình kiểm toán')
    if retrain_financial:
        financial_model = build_fraud_model(anomaly_df)
        st.sidebar.success('Đã huấn luyện lại mô hình tài chính')

    with tabs[0]:
        st.header('Bảng điều khiển tổng quan')
        audit_count = len(audit_df)
        anomaly_rate = float(audit_df['Anomaly_Label'].mean()) if 'Anomaly_Label' in audit_df.columns else 0.0
        avg_amount = float(audit_df['Amount'].dropna().mean()) if 'Amount' in audit_df.columns else 0.0
        total_extracted = float(prepare_audit_summary(audit_df)['Amount_Total'].dropna().sum()) if not audit_df.empty else 0.0
        cols = st.columns(4)
        cols[0].metric('Số bản ghi kiểm toán', f'{audit_count}')
        cols[1].metric('Tỷ lệ bất thường', f'{anomaly_rate:.2%}')
        cols[2].metric('Giá trị trung bình', f'{avg_amount:.2f}')
        cols[3].metric('Tổng trích xuất', f'{total_extracted:.2f}')

        st.markdown('---')
        if px is not None:
            st.subheader('Phân bố Amount theo nhãn')
            if 'Anomaly_Label' in audit_df.columns and 'Amount' in audit_df.columns:
                fig = px.box(audit_df, x='Anomaly_Label', y='Amount', points='all', title='Phân bố Amount theo nhãn bất thường')
                show_fig(fig, key='amount_dist')
            st.subheader('Ma trận tương quan')
            nums = anomaly_df.select_dtypes(include=['number']).columns.tolist()
            if nums:
                fig = px.imshow(anomaly_df[nums].corr(), text_auto=True, aspect='auto', color_continuous_scale='RdBu', title='Ma trận tương quan')
                show_fig(fig, key='corr_overview')

    with tabs[1]:
        st.header('So sánh hai bộ dữ liệu')
        c1, c2, c3 = st.columns(3)
        c1.metric('Số bản ghi kiểm toán', f'{len(audit_df)}')
        c2.metric('Số bản ghi tài chính', f'{len(anomaly_df)}')
        if 'Financial_Status' in anomaly_df.columns:
            status_count = len(anomaly_df['Financial_Status'].unique())
        else:
            status_count = 0
        c3.metric('Số trạng thái', f'{status_count}')
        st.markdown('---')
        if 'Anomaly_Label' in audit_df.columns:
            st.bar_chart(audit_df['Anomaly_Label'].value_counts())

    with tabs[2]:
        st.header('Bộ dữ liệu kiểm toán')
        filtered = audit_df.copy()
        if 'Document_Type' in audit_df.columns and 'selected_doc_type' in locals() and selected_doc_type != 'Tất cả':
            filtered = filtered[filtered['Document_Type'] == selected_doc_type]
        if 'selected_anomaly' in locals() and selected_anomaly != 'Tất cả':
            filtered = filtered[filtered['Anomaly_Label'] == selected_anomaly]
        st.subheader('Xem trước dữ liệu')
        st.dataframe(filtered.head(10).astype(str), use_container_width=True)
        st.markdown('---')
        st.subheader('Phân tích nhanh')
        if 'Document_Type' in filtered.columns:
            st.bar_chart(filtered['Document_Type'].value_counts())

        st.markdown('#### Mô hình dự đoán nhãn bất thường')
        if anomaly_model is None:
            st.error('Không có mô hình kiểm toán')
        else:
            st.metric('Độ chính xác mô hình', f"{anomaly_model['accuracy']:.2f}")
            st.dataframe(pd.DataFrame(anomaly_model['confusion']))
            st.dataframe(pd.DataFrame(anomaly_model['report']).transpose())
            st.markdown('##### Dự đoán nhanh')
            doc_choice = st.selectbox('Chọn Document_ID', ['---'] + (audit_df['Document_ID'].astype(str).tolist()[:50] if 'Document_ID' in audit_df.columns else []))
            if doc_choice and doc_choice != '---':
                row = audit_df[audit_df['Document_ID'] == doc_choice].iloc[0]
                pred, prob = predict_audit_anomaly(anomaly_model, row.get('Document_Type', ''), row.get('Amount', 0), row.get('Text_Content', ''))
                st.success(f'Dự đoán: {pred} - Xác suất: {prob:.2f}' if prob is not None else f'Dự đoán: {pred}')

    with tabs[3]:
        st.header('Bộ dữ liệu tài chính')
        st.dataframe(anomaly_df.head(10).astype(str), use_container_width=True)
        nums = anomaly_df.select_dtypes(include=['number']).columns.tolist()
        if nums and px is not None:
            f = px.imshow(anomaly_df[nums].corr(), text_auto=True, aspect='auto', color_continuous_scale='RdBu', title='Ma trận tương quan tài chính')
            show_fig(f, key='corr_fin')

    with tabs[4]:
        st.header('Mô hình phân tích')
        if financial_model is None:
            st.error('Không có mô hình trạng thái tài chính')
        else:
            st.metric('Độ chính xác', f"{financial_model['accuracy']:.2f}")
            st.dataframe(pd.DataFrame(financial_model['confusion'], index=financial_model.get('labels'), columns=financial_model.get('labels')))
            st.dataframe(pd.DataFrame(financial_model['report']).transpose())

    st.sidebar.header('Các bộ dữ liệu')
    st.sidebar.write('- financial_audit_dataset.csv')
    st.sidebar.write('- Financial Statement Anomaly Dataset.csv')


if __name__ == '__main__':
    main()
