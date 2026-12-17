import os
import re
import unicodedata
import mimetypes
from collections import Counter

import streamlit as st
from PIL import Image

IMAGE_FOLDER = "images"
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif")

st.set_page_config(
    page_title="Phong Boutique | Tra cứu ảnh",
    page_icon="👗",
    layout="centered",
)

# ---------- GIAO DIỆN (CSS) ----------
st.markdown(
    """
<style>
#MainMenu, footer, header [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] {visibility: hidden; height: 0;}
.block-container {padding-top: 2rem; padding-bottom: 4rem; max-width: 760px;}

.stApp {
  background:
    radial-gradient(900px 420px at 50% -10%, rgba(212,175,55,.16), transparent 60%),
    #0E0E10;
}

.hero {text-align:center; padding: 1.2rem 0 1.4rem;}
.hero .badge {
  display:inline-block; padding:.25rem .85rem; border-radius:999px;
  border:1px solid rgba(212,175,55,.45); color:#D4AF37;
  font-size:.72rem; letter-spacing:.18em; text-transform:uppercase;
  background:rgba(212,175,55,.08);
}
.hero h1 {
  font-size:2.3rem; line-height:1.15; margin:.9rem 0 .4rem; font-weight:800;
  background:linear-gradient(90deg,#F6E7A8,#D4AF37 55%,#A8842C);
  -webkit-background-clip:text; background-clip:text; color:transparent;
}
.hero p {color:#A9A59A; font-size:.98rem; margin:0;}

/* Ô tìm kiếm */
div[data-testid="stTextInput"] input {
  background:#17171A; border:1px solid #2B2B30; border-radius:16px;
  padding:.95rem 1.1rem; font-size:1.05rem; color:#F2EFE6;
  box-shadow:0 8px 30px rgba(0,0,0,.35); transition:all .2s ease;
}
div[data-testid="stTextInput"] input:focus {
  border-color:#D4AF37; box-shadow:0 0 0 3px rgba(212,175,55,.18), 0 8px 30px rgba(0,0,0,.35);
}
div[data-testid="stTextInput"] label {display:none;}

/* Nút gợi ý & nút tải */
.stButton > button, .stDownloadButton > button {
  border-radius:999px; border:1px solid #2F2F35; background:#17171A; color:#E8E2CF;
  padding:.35rem .9rem; font-size:.88rem; transition:all .18s ease; width:100%;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color:#D4AF37; color:#D4AF37; transform:translateY(-1px);
  box-shadow:0 6px 18px rgba(212,175,55,.15);
}

/* Thẻ ảnh */
div[data-testid="stImage"] img {
  border-radius:16px; border:1px solid #26262B;
  box-shadow:0 10px 28px rgba(0,0,0,.45); transition:transform .25s ease;
}
div[data-testid="stImage"] img:hover {transform:scale(1.02);}
div[data-testid="stCaptionContainer"] {color:#A9A59A; text-align:center;}

.result-bar {
  display:flex; justify-content:space-between; align-items:center;
  padding:.7rem 1rem; margin:1rem 0 1.1rem; border-radius:14px;
  background:rgba(212,175,55,.08); border:1px solid rgba(212,175,55,.25); color:#EDE3B8;
  font-size:.95rem;
}
.empty {
  text-align:center; padding:2rem 1rem; border-radius:16px; margin-top:1rem;
  background:#17171A; border:1px dashed #34343A; color:#A9A59A;
}
.empty .big {font-size:2rem;}
.tip {
  margin-top:1.4rem; padding:.8rem 1rem; border-radius:14px; background:#141417;
  border:1px solid #232328; color:#A9A59A; font-size:.88rem;
}
.footer {text-align:center; color:#5F5C54; font-size:.78rem; margin-top:2.5rem;}
</style>
""",
    unsafe_allow_html=True,
)

# ---------- HÀM XỬ LÝ ----------
def normalize(text: str) -> str:
    """Bỏ dấu, hạ chữ thường, đổi _ - thành khoảng trắng để tìm 'ao thun' vẫn ra 'áo thun'."""
    text = text.replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = re.sub(r"[_\-]+", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


@st.cache_data(show_spinner=False)
def list_images(folder: str):
    if not os.path.exists(folder):
        return []
    files = [f for f in sorted(os.listdir(folder)) if f.lower().endswith(IMAGE_EXTS)]
    return [(os.path.join(folder, f), os.path.splitext(f)[0], normalize(os.path.splitext(f)[0])) for f in files]


def find_all_product_images(query: str):
    tokens = normalize(query).split()
    if not tokens:
        return []
    return [(p, n) for p, n, norm in list_images(IMAGE_FOLDER) if all(t in norm for t in tokens)]


def pretty_name(stem: str) -> str:
    return re.sub(r"[_\-]+", " ", stem).strip().capitalize()


def top_keywords(n=6):
    """Gợi ý nhanh: các bộ sưu tập (tên ảnh bỏ tiền tố HOODIE và số thứ tự) có nhiều ảnh nhất."""
    counter = Counter()
    for _, stem, _ in list_images(IMAGE_FOLDER):
        series = re.sub(r"\(\d+\)", "", stem)
        series = re.sub(r"^hoodie\s+", "", series, flags=re.I)
        series = re.sub(r"\s+", " ", series).strip()
        if series:
            counter[series] += 1
    return [w for w, c in counter.most_common(n) if c >= 2]


def set_query(value: str):
    st.session_state["q"] = value


# ---------- BỐ CỤC ----------
st.markdown(
    """
<div class="hero">
  <span class="badge">Phong Boutique</span>
  <h1>Tra cứu ảnh thời trang</h1>
  <p>Gõ tên sản phẩm hoặc bấm micro trên bàn phím để nói.</p>
</div>
""",
    unsafe_allow_html=True,
)

search_query = st.text_input(
    "Tên sản phẩm",
    key="q",
    placeholder="🔍  Ví dụ: áo thun đen, quần short...",
)

# Nút gợi ý nhanh
suggestions = top_keywords()
if suggestions and not search_query:
    st.caption("Gợi ý tìm nhanh")
    cols = st.columns(3)
    for i, s in enumerate(suggestions):
        cols[i % 3].button(s, key=f"sg_{i}", on_click=set_query, args=(s,))

# ---------- KẾT QUẢ ----------
if search_query:
    with st.spinner("Đang tìm ảnh trong kho..."):
        results = find_all_product_images(search_query)

    if results:
        st.markdown(
            f'<div class="result-bar"><span>Tìm thấy <b>{len(results)}</b> ảnh</span>'
            f'<span>“{search_query}”</span></div>',
            unsafe_allow_html=True,
        )
        cols = st.columns(2)
        for i, (path, stem) in enumerate(results):
            with cols[i % 2]:
                st.image(Image.open(path), use_container_width=True)
                st.caption(pretty_name(stem))
                with open(path, "rb") as f:
                    st.download_button(
                        "⬇ Tải ảnh",
                        data=f.read(),
                        file_name=os.path.basename(path),
                        mime=mimetypes.guess_type(path)[0] or "image/jpeg",
                        key=f"dl_{i}",
                    )
    else:
        st.markdown(
            '<div class="empty"><div class="big">🧐</div>'
            "Không tìm thấy ảnh sản phẩm này trong kho.<br>Hãy thử từ khóa khác nhé!</div>",
            unsafe_allow_html=True,
        )

# ---------- MẸO ----------
st.markdown(
    """
<div class="tip">
  <b>🎙️ Mẹo nhập bằng giọng nói trên điện thoại Samsung</b><br>
  Nếu app không nhận diện được tiếng Việt, hãy tìm biểu tượng bánh răng ⚙️ trên bàn phím Samsung
  → chọn <b>Nhập bằng giọng nói</b> → chọn <b>Nhập bằng giọng nói của Google</b>.
</div>
""",
    unsafe_allow_html=True,
)

st.markdown('<div class="footer">© Phong Boutique</div>', unsafe_allow_html=True)
