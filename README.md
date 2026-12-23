<div align="center">

# 📊 PHÂN TÍCH DỮ LIỆU TÀI CHÍNH QUY MÔ LỚN

### 🎓 Bài Tập Cuối Kỳ · **Nhóm 5 — Lớp 3**

*Vector Embedding & PCA · Ứng dụng RAG Tài chính · Streaming Crypto Market Explorer*

<br/>

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Redpanda](https://img.shields.io/badge/Redpanda-v23.1-E2401B?style=for-the-badge&logo=apachekafka&logoColor=white)
![Apache Flink](https://img.shields.io/badge/Apache%20Flink-1.19%20SQL-E6526F?style=for-the-badge&logo=apacheflink&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-PCA-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)

<br/>

[🧭 Tổng quan](#-tổng-quan-3-phần) · [🏗️ Kiến trúc Phần III](#️-kiến-trúc-hệ-thống-phần-iii) · [📁 Cấu trúc thư mục](#-cấu-trúc-thư-mục) · [🚀 Hướng dẫn chạy](#-hướng-dẫn-cài-đặt--chạy-nhanh) · [👥 Thành viên](#-thành-viên-nhóm-nhóm-5--lớp-3)

</div>

---

## 🧭 Tổng quan 3 phần

| Phần | Chủ đề | Công nghệ cốt lõi | Thư mục |
| :---: | :--- | :--- | :---: |
| 🟣 **Phần I** | **Vector Embedding & PCA** — Biểu diễn tên thành vector 384 chiều, tính Cosine Similarity và trực quan hóa 2D/3D | `Python` · `NumPy` · `Scikit-learn` · `Matplotlib` · `Jupyter` | [`part1/`](part1/) |
| 🔵 **Phần II** | **RAG Tài chính** — Ứng dụng hỏi đáp tài liệu báo cáo tài chính thuần văn bản (`.txt`, `.pdf`) kèm trích dẫn nguồn | `Streamlit` · `all-MiniLM-L6-v2` · `pypdf` · `OpenAI/Groq API` | [`part2/`](part2/) |
| 🟢 **Phần III** | **Crypto Market Explorer** — Streaming giá 5 cặp crypto gần thời gian thực (`BTC`, `ETH`, `SOL`, `DOGE`, `XRP / USD`) | `Alpaca API` · `Redpanda` · `Apache Flink 1.19` · `Docker` · `Streamlit` · `Plotly` | [`part3/`](part3/) |

---

## 🏗️ Kiến trúc hệ thống Phần III

![Kiến trúc hệ thống Crypto Market Explorer](./part3/logs/architecture_part3.jpg)

<br/>

> [!NOTE]
> **5 cặp tiền mã hóa theo dõi:** `BTC/USD` · `ETH/USD` · `SOL/USD` · `DOGE/USD` · `XRP/USD`  
> **Cửa sổ xử lý:** `TUMBLE` 1 phút trên Apache Flink tính `OHLCV`, `OHLC4`, `SMA-20`, `Cutler's RSI-14`, biên độ nến (`%`) và phát hiện bất thường bằng **Z-score trượt 30 nến** trên 5 tab Streamlit.

---

## 📁 Cấu trúc thư mục

```text
final_exam_group_3_5/
├── 🟣 part1/
│   ├── Phan1_embedding.ipynb              # Notebook tính Cosine Similarity & vẽ PCA 2D/3D
│   ├── calculate_cosine_similarity.py     # Script tính Cosine Similarity giữa các vector
│   ├── Embedding Vector.txt               # Dữ liệu vector 384 chiều
│   ├── pca_2d (1).png                     # Biểu đồ PCA 2D
│   └── pca_3d (1).png                     # Biểu đồ PCA 3D
├── 🔵 part2/
│   ├── app.py                             # Ứng dụng Streamlit RAG hỏi đáp tài liệu tài chính
│   ├── requirements.txt                   # Thư viện riêng cho Phần II (pypdf, openai, ...)
│   └── data/                              # Báo cáo tài chính mẫu (.pdf, .txt)
├── 🟢 part3/
│   ├── docker-compose.yml                 # Hạ tầng Redpanda (2 broker + Console) & Apache Flink 1.19
│   ├── Dockerfile-sql                     # Image Flink kèm Kafka & JSON SQL connector
│   ├── ddl.sql                            # Flink SQL job (TUMBLE 1 phút -> market-metrics-1m)
│   ├── datacontract.md                    # Hợp đồng dữ liệu JSON cho các topic Redpanda
│   ├── architecture_part3.jpg             # Sơ đồ kiến trúc hệ thống
│   ├── pipeline/
│   │   └── price_producer.py              # Producer lấy nến 1 phút từ Alpaca đẩy vào crypto-prices
│   ├── explorer/                          # Mô-đun phân tích (KPI, chuẩn hóa, Z-score) & biểu đồ Plotly
│   ├── app_dashboard.py                   # Dashboard Streamlit 5 tab (Light Mode)
│   ├── legacy/                            # Phiên bản thử nghiệm trước (FinBERT ONNX + Paper Trading)
│   ├── config/.env.example                # Mẫu cấu hình biến môi trường
│   └── README.md                          # Hướng dẫn chi tiết riêng cho Phần III
├── 📄 requirements.txt                    # Thư viện chung của dự án
└── 📘 README.md
```

---

## 🚀 Hướng dẫn cài đặt & chạy nhanh

### ⚙️ Bước 0: Thiết lập môi trường Python *(tại thư mục gốc)*
```powershell
python -m venv .venv
.venv\Scripts\Activate
pip install -r requirements.txt
pip install -r part2\requirements.txt
```

### 🟣 Phần I — Embedding & Cosine Similarity
```powershell
cd part1
python calculate_cosine_similarity.py
cd ..
```
> [!TIP]
> Mở [`part1/Phan1_embedding.ipynb`](part1/Phan1_embedding.ipynb) bằng VS Code / Jupyter (chọn kernel `.venv`) rồi bấm **Run All** để xem biểu đồ PCA 2D/3D.

### 🔵 Phần II — RAG Hỏi đáp Tài liệu Tài chính
```powershell
streamlit run part2\app.py
```
Mở trình duyệt tại **`http://localhost:8501`** và tải tệp mẫu trong `part2/data/` *(không cần nhập API Key vẫn chạy được chế độ truy xuất trực tiếp)*.

### 🟢 Phần III — Crypto Market Explorer *(yêu cầu Docker Desktop đang bật)*
```powershell
cd part3
Copy-Item config\.env.example config\.env   # Chỉ cần làm lần đầu
docker compose up -d
docker exec redpanda-1 rpk topic create crypto-prices market-metrics-1m
docker compose run --rm sql-client
```

Mở **2 terminal** đứng tại `part3/` *(đã kích hoạt `..\.venv\Scripts\Activate`)*:
- **Terminal 1 (Thu thập giá):** `python pipeline\price_producer.py`
- **Terminal 2 (Dashboard):** `streamlit run app_dashboard.py`

| Dịch vụ | Đường dẫn truy cập | Chức năng |
| :--- | :--- | :--- |
| 🎨 **Streamlit Dashboard** | http://localhost:8501 | 5 tab: *Overview, Price Explorer, Comparison, Activity, System Monitor* |
| ⚡ **Apache Flink Web UI** | http://localhost:8081 | Theo dõi trạng thái job `crypto-market-explorer-1m` (`RUNNING`) |
| 🐼 **Redpanda Console** | http://localhost:8080 | Xem trực tiếp các topic `crypto-prices`, `market-metrics-1m` & JSON |

*(Xem hướng dẫn chi tiết riêng cho Phần III tại [`part3/README.md`](part3/README.md).)*

---

## 👥 Thành viên nhóm (Nhóm 5 — Lớp 3)

| STT | Họ và tên | Mã sinh viên | Vai trò / Phụ trách |
| :---: | :--- | :--- | :--- |
| 1 | **Vũ Tuấn Anh** | `B23DCTC013` | Hạ tầng Docker & Pipeline Phần III |
| 2 | **Đinh Thùy Anh** | `B23DCTC003` | Phần I — Embedding |
| 3 | **Nguyễn Thảo Nguyên** | `B23DCTC079` | Dashboard & Analytics Phần III |
| 4 | **Nguyễn Quang Minh** | `B23DCTC067` | Phần II — RAG |

---

<div align="center">
  <sub>Học phần <b>Phân tích Dữ liệu Tài chính Quy mô lớn</b> · Học kỳ I năm học 2026–2027</sub>
</div>
