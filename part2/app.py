import re
from typing import List, Dict, Tuple
import numpy as np
import streamlit as st
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from openai import OpenAI

st.set_page_config(
    page_title="RAG Hỏi đáp Tài liệu Tài chính",
    page_icon="📄",
    layout="wide",
)

# --- Tải mô hình Embedding (cache để không tải lại mỗi lần tương tác) ---
@st.cache_resource
def load_embedding_model(model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
    return SentenceTransformer(model_name)


# --- Bước 1: Nạp và chia đoạn tài liệu ---
def extract_text(uploaded_file) -> str:
    if uploaded_file.name.lower().endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")
    if uploaded_file.name.lower().endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
    return ""


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> List[str]:
    clean_text = re.sub(r"\s+", " ", text).strip()
    if not clean_text:
        return []
    chunks = []
    start = 0
    step = max(chunk_size - overlap, 1)
    while start < len(clean_text):
        end = start + chunk_size
        chunks.append(clean_text[start:end].strip())
        if end >= len(clean_text):
            break
        start += step
    return chunks


# --- Bước 2: Embedding tài liệu ---
def embed_texts(model: SentenceTransformer, texts: List[str]) -> np.ndarray:
    embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(embeddings, dtype=np.float32)


# --- Bước 3: Truy xuất Top-k theo Cosine Similarity ---
def retrieve_chunks(
    query: str,
    model: SentenceTransformer,
    chunks: List[str],
    chunk_embeddings: np.ndarray,
    top_k: int = 3,
) -> List[Dict]:
    q_vec = model.encode([query], normalize_embeddings=True, show_progress_bar=False)[0]
    scores = np.dot(chunk_embeddings, q_vec)
    top_indices = np.argsort(scores)[::-1][:top_k]
    results = []
    for rank, idx in enumerate(top_indices, start=1):
        results.append(
            {
                "rank": rank,
                "chunk_id": int(idx) + 1,
                "score": float(scores[idx]),
                "content": chunks[int(idx)],
            }
        )
    return results


# --- Bước 4: Tăng cường Prompt & Sinh câu trả lời ---
def generate_answer(
    query: str,
    retrieved: List[Dict],
    api_key: str,
    base_url: str,
    model_name: str,
) -> Tuple[str, str]:
    context_blocks = [
        f"[Đoạn #{item['chunk_id']} | Cosine={item['score']:.4f}]\n{item['content']}"
        for item in retrieved
    ]
    context_str = "\n\n".join(context_blocks)

    prompt = (
        "Bạn là trợ lý phân tích tài liệu tài chính. "
        "Chỉ trả lời câu hỏi dựa trên NGỮ CẢNH được cung cấp bên dưới. "
        "Nếu thông tin không có trong ngữ cảnh, hãy trả lời: "
        "'Tài liệu được cung cấp không chứa thông tin để trả lời câu hỏi này.' "
        "Khi trả lời, hãy ghi rõ mã đoạn trích dẫn (ví dụ: [Đoạn #2]).\n\n"
        f"NGỮ CẢNH:\n{context_str}\n\n"
        f"CÂU HỎI: {query}\n"
        "TRẢ LỜI:"
    )

    if not api_key.strip():
        fallback = (
            "*(Chưa nhập API Key của LLM — hệ thống đang hiển thị kết quả ở chế độ truy xuất trực tiếp.)*\n\n"
            f"Đoạn văn bản liên quan nhất với câu hỏi là **[Đoạn #{retrieved[0]['chunk_id']}]** "
            f"(độ tương đồng Cosine = `{retrieved[0]['score']:.4f}`):\n\n"
            f"> {retrieved[0]['content']}"
        )
        return fallback, prompt

    client = OpenAI(api_key=api_key.strip(), base_url=base_url.strip() or None)
    response = client.chat.completions.create(
        model=model_name.strip(),
        messages=[
            {"role": "system", "content": "Trả lời ngắn gọn, chính xác bằng tiếng Việt, bám sát ngữ cảnh."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.1,
    )
    return response.choices[0].message.content, prompt


# --- Bước 5: Giao diện Streamlit ---
st.title("📄 Ứng dụng RAG Hỏi đáp Tài liệu Tài chính")
st.caption("Quy trình: Nạp văn bản → Chia đoạn (Chunking) → Embedding (all-MiniLM-L6-v2) → Truy xuất Cosine → Trả lời kèm trích nguồn")

with st.sidebar:
    st.header("Cấu hình hệ thống")
    uploaded_file = st.file_uploader("Tải tài liệu tài chính (.txt, .pdf)", type=["txt", "pdf"])

    st.subheader("Tham số RAG")
    chunk_size = st.slider("Kích thước đoạn (ký tự)", 200, 1200, 500, 50)
    overlap = st.slider("Độ chồng lấp (ký tự)", 0, 200, 80, 20)
    top_k = st.slider("Số đoạn truy xuất (Top-k)", 1, 6, 3)

    st.subheader("Cấu hình LLM API (tùy chọn)")
    api_key = st.text_input("API Key (OpenAI / Groq / Gemini)", type="password")
    base_url = st.text_input(
        "Base URL",
        value="https://api.groq.com/openai/v1",
        help="Groq: https://api.groq.com/openai/v1 | OpenAI: để trống",
    )
    llm_model = st.text_input("Tên model", value="llama-3.3-70b-versatile")

# Xử lý lập chỉ mục khi có tệp tải lên
if uploaded_file is not None:
    file_sig = (uploaded_file.name, uploaded_file.size, chunk_size, overlap)
    if st.session_state.get("file_sig") != file_sig:
        with st.spinner("Đang đọc tài liệu, chia đoạn và tạo vector embedding..."):
            raw_text = extract_text(uploaded_file)
            chunks = chunk_text(raw_text, chunk_size=chunk_size, overlap=overlap)
            model = load_embedding_model()
            embeddings = embed_texts(model, chunks) if chunks else np.array([])
            st.session_state["file_sig"] = file_sig
            st.session_state["chunks"] = chunks
            st.session_state["embeddings"] = embeddings

    chunks = st.session_state.get("chunks", [])
    embeddings = st.session_state.get("embeddings", np.array([]))

    if not chunks:
        st.error("Không trích xuất được văn bản từ tệp đã tải lên.")
    else:
        st.success(f"Đã lập chỉ mục thành công: **{len(chunks)} phân đoạn** (vector {embeddings.shape[1]} chiều).")

        query = st.text_input(
            "Nhập câu hỏi về tài liệu tài chính:",
            placeholder="Ví dụ: Rủi ro chính ảnh hưởng đến doanh thu năm nay là gì?",
        )

        if st.button("Truy vấn RAG", type="primary") and query.strip():
            model = load_embedding_model()
            with st.spinner("Đang truy xuất ngữ cảnh và tổng hợp câu trả lời..."):
                retrieved = retrieve_chunks(query, model, chunks, embeddings, top_k=top_k)
                try:
                    answer, final_prompt = generate_answer(query, retrieved, api_key, base_url, llm_model)
                except Exception as exc:
                    st.error(f"Lỗi khi gọi API LLM: {exc}")
                    answer, final_prompt = "", ""

            if answer:
                st.subheader("Câu trả lời của hệ thống")
                st.markdown(answer)

            st.subheader("Trích đoạn nguồn tham chiếu (Source Chunks)")
            for item in retrieved:
                with st.expander(
                    f"Hạng {item['rank']} — Đoạn #{item['chunk_id']} | Cosine Similarity: {item['score']:.4f}",
                    expanded=(item["rank"] == 1),
                ):
                    st.write(item["content"])

            with st.expander("Xem Prompt tăng cường đã gửi tới LLM"):
                st.code(final_prompt, language="text")
else:
    st.info("Vui lòng tải lên một tệp tài liệu tài chính (.txt hoặc .pdf thuần văn bản) ở thanh bên trái để bắt đầu.")