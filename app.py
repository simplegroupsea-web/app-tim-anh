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
    page_icon="✨",
    layout="centered",
)

# ---------- GIAO DIỆN (CSS) ----------
st.markdown(
    """
<style>
#MainMenu, footer, header [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] {visibility: hidden; height: 0;}
.block-container {padding-top: 2rem; padding-bottom: 4rem; max-width: 780px;}

/* Nền cực quang chuyển động + lưới mờ */
.stApp {
  background:
    radial-gradient(700px 380px at 15% -5%, rgba(212,175,55,.22), transparent 60%),
    radial-gradient(640px 360px at 90% 0%, rgba(124,92,255,.20), transparent 60%),
    radial-gradient(600px 340px at 50% 105%, rgba(0,200,255,.12), transparent 60%),
    #0A0A0D;
  background-size: 140% 140%, 140% 140%, 140% 140%, auto;
  animation: aurora 16s ease-in-out infinite alternate;
}
.stApp::before {
  content:""; position:fixed; inset:0; pointer-events:none; z-index:0;
  background-image:
    linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px);
  background-size: 42px 42px;
  mask-image: radial-gradient(ellipse at 50% 0%, #000 20%, transparent 75%);
  -webkit-mask-image: radial-gradient(ellipse at 50% 0%, #000 20%, transparent 75%);
}
@keyframes aurora {
  0%   {background-position: 0% 0%, 100% 0%, 50% 100%, 0 0;}
  100% {background-position: 25% 15%, 75% 20%, 60% 85%, 0 0;}
}

/* Đầu trang */
.hero {text-align:center; padding: 1rem 0 1.2rem; position:relative; z-index:1;}
.hero .badge {
  display:inline-flex; align-items:center; gap:.5rem; padding:.3rem .9rem; border-radius:999px;
  border:1px solid rgba(212,175,55,.45); color:#F1DC8A; font-size:.72rem;
  letter-spacing:.2em; text-transform:uppercase;
  background:rgba(212,175,55,.08); backdrop-filter: blur(6px);
}
.hero .dot {width:7px; height:7px; border-radius:50%; background:#58F2A6; box-shadow:0 0 10px #58F2A6; animation:pulse 1.6s infinite;}
@keyframes pulse {0%,100%{opacity:1; transform:scale(1);} 50%{opacity:.35; transform:scale(.7);}}
.hero h1 {
  font-size:2.5rem; line-height:1.12; margin:.9rem 0 .5rem; font-weight:800; letter-spacing:-.02em;
  background:linear-gradient(90deg,#F6E7A8,#D4AF37,#B9A4FF,#6FE3FF,#F6E7A8);
  background-size:300% 100%; -webkit-background-clip:text; background-clip:text; color:transparent;
  animation: shimmer 7s linear infinite;
}
@keyframes shimmer {0%{background-position:0% 50%;} 100%{background-position:300% 50%;}}
.hero p {color:#A9A59A; font-size:1rem; margin:0;}
.hero p::after {content:"▍"; color:#D4AF37; margin-left:3px; animation: blink 1s steps(2) infinite;}
@keyframes blink {50%{opacity:0;}}

/* Ô tìm kiếm phát sáng */
div[data-testid="stTextInput"] input {
  background:rgba(23,23,26,.85); border:1px solid rgba(212,175,55,.35); border-radius:18px;
  padding:1rem 1.2rem; font-size:1.05rem; color:#F2EFE6; backdrop-filter: blur(8px);
  animation: glow 3.5s ease-in-out infinite; transition:border-color .2s ease;
}
@keyframes glow {
  0%,100% {box-shadow:0 0 0 0 rgba(212,175,55,.0), 0 0 22px rgba(212,175,55,.16), 0 10px 30px rgba(0,0,0,.4);}
  50%     {box-shadow:0 0 0 3px rgba(124,92,255,.10), 0 0 30px rgba(124,92,255,.28), 0 10px 30px rgba(0,0,0,.4);}
}
div[data-testid="stTextInput"] input:focus {border-color:#D4AF37;}
div[data-testid="stTextInput"] label {display:none;}

/* Thẻ thống kê */
.stats {display:grid; grid-template-columns:repeat(3,1fr); gap:.7rem; margin:1.1rem 0 .4rem;}
.stat {
  padding:.9rem .6rem; text-align:center; border-radius:16px;
  background:linear-gradient(160deg, rgba(255,255,255,.06), rgba(255,255,255,.015));
  border:1px solid rgba(255,255,255,.08); backdrop-filter: blur(8px);
  animation: rise .7s ease both;
}
.stat:nth-child(2){animation-delay:.1s;} .stat:nth-child(3){animation-delay:.2s;}
.stat b {display:block; font-size:1.55rem; background:linear-gradient(90deg,#F6E7A8,#D4AF37); -webkit-background-clip:text; background-clip:text; color:transparent;}
.stat span {font-size:.74rem; color:#A9A59A; letter-spacing:.06em; text-transform:uppercase;}
@keyframes rise {from{opacity:0; transform:translateY(14px);} to{opacity:1; transform:none;}}

/* Nút gợi ý & nút tải */
.stButton > button, .stDownloadButton > button {
  border-radius:999px; border:1px solid rgba(255,255,255,.12); background:rgba(255,255,255,.05);
  color:#EDE7D2; padding:.4rem .9rem; font-size:.88rem; width:100%; backdrop-filter: blur(6px);
  transition:all .2s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color:#D4AF37; color:#fff; transform:translateY(-2px);
  background:linear-gradient(90deg, rgba(212,175,55,.22), rgba(124,92,255,.22));
  box-shadow:0 8px 24px rgba(124,92,255,.25);
}

/* Thanh kết quả + thẻ ảnh */
.result-bar {
  display:flex; justify-content:space-between; align-items:center; gap:.6rem;
  padding:.75rem 1rem; margin:1.1rem 0 1.2rem; border-radius:16px; color:#EDE3B8; font-size:.95rem;
  background:linear-gradient(90deg, rgba(212,175,55,.14), rgba(124,92,255,.14));
  border:1px solid rgba(212,175,55,.3); backdrop-filter: blur(8px);
}
.result-bar .q {color:#C9C3AE; font-style:italic; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;}
div[data-testid="stImage"] {animation: rise .6s ease both;}
div[data-testid="stImage"] img {
  border-radius:18px; border:1px solid rgba(255,255,255,.08);
  box-shadow:0 14px 34px rgba(0,0,0,.5); transition:transform .3s ease, box-shadow .3s ease;
}
div[data-testid="stImage"] img:hover {transform:translateY(-4px) scale(1.015); box-shadow:0 20px 44px rgba(124,92,255,.28);}
div[data-testid="stCaptionContainer"] {color:#A9A59A; text-align:center;}

.empty {
  text-align:center; padding:2rem 1rem; border-radius:18px; margin-top:1rem; color:#A9A59A;
  background:rgba(255,255,255,.03); border:1px dashed rgba(255,255,255,.18);
}
.empty .big {font-size:2rem;}
.tip {
  margin-top:1.6rem; padding:.9rem 1.1rem; border-radius:16px; color:#B9B5A8; font-size:.9rem; line-height:1.55;
  background:linear-gradient(160deg, rgba(255,255,255,.05), rgba(255,255,255,.015));
  border:1px solid rgba(255,255,255,.08); backdrop-filter: blur(8px);
}
.tip b {color:#F1DC8A;}
.footer {text-align:center; color:#5F5C54; font-size:.78rem; margin-top:2.5rem;}

/* ===== Tối ưu cho điện thoại ===== */
div[data-testid="stHorizontalBlock"] {flex-direction: row !important; flex-wrap: wrap !important; gap: .6rem !important;}
div[data-testid="stColumn"], div[data-testid="column"] {min-width: 0 !important; width: auto !important; flex: 1 1 30% !important;}
.stButton > button p {overflow:hidden; text-overflow:ellipsis; white-space:nowrap; margin:0;}

@media (max-width: 640px) {
  .block-container {padding-left: .9rem; padding-right: .9rem; padding-top: 1.2rem;}
  .hero h1 {font-size: 1.7rem;}
  .hero p {font-size: .85rem;}
  .hero .badge {font-size: .6rem; letter-spacing: .12em; padding: .25rem .7rem;}
  div[data-testid="stTextInput"] input {font-size: .95rem; padding: .85rem 1rem;}
  .stats {gap: .4rem;}
  .stat {padding: .7rem .3rem;}
  .stat b {font-size: 1.25rem;}
  .stat span {font-size: .58rem; letter-spacing: 0;}
  .stButton > button, .stDownloadButton > button {font-size: .78rem; padding: .35rem .5rem;}
  .result-bar {font-size: .82rem; padding: .6rem .8rem;}
  div[data-testid="stCaptionContainer"] p {font-size: .75rem;}
  .tip {font-size: .8rem; padding: .75rem .9rem;}
  .empty {font-size: .9rem;}
}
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
    """Quét ảnh trong thư mục `images` (kể cả thư mục con) và cả thư mục gốc của app."""
    found, seen = [], set()

    def add(path: str):
        fname = os.path.basename(path)
        if not fname.lower().endswith(IMAGE_EXTS) or fname in seen:
            return
        seen.add(fname)
        stem = os.path.splitext(fname)[0]
        found.append((path, stem, normalize(stem)))

    if os.path.isdir(folder):
        for root, _, files in os.walk(folder):
            for f in sorted(files):
                add(os.path.join(root, f))
    for f in sorted(os.listdir(".")):
        if os.path.isfile(f):
            add(f)
    return found


def find_all_product_images(query: str):
    tokens = normalize(query).split()
    if not tokens:
        return []
    return [(p, n) for p, n, norm in list_images(IMAGE_FOLDER) if all(t in norm for t in tokens)]


def pretty_name(stem: str) -> str:
    return re.sub(r"[_\-]+", " ", stem).strip().capitalize()


def series_of(stem: str) -> str:
    """Tên bộ sưu tập: bỏ số thứ tự (n) và tiền tố HOODIE."""
    series = re.sub(r"\(\d+\)", "", stem)
    series = re.sub(r"^hoodie\s+", "", series, flags=re.I)
    return re.sub(r"\s+", " ", series).strip()


def series_counter():
    counter = Counter()
    for _, stem, _ in list_images(IMAGE_FOLDER):
        s = series_of(stem)
        if s:
            counter[s] += 1
    return counter


def set_query(value: str):
    st.session_state["q"] = value


# ---------- BỐ CỤC ----------
st.markdown(
    """
<div class="hero">
  <span class="badge"><span class="dot"></span>Phong Boutique · Smart Search</span>
  <h1>Tìm ảnh thời trang<br>trong một giây</h1>
  <p>Gõ tên sản phẩm hoặc bấm micro trên bàn phím để nói</p>
</div>
""",
    unsafe_allow_html=True,
)

search_query = st.text_input(
    "Tên sản phẩm",
    key="q",
    placeholder="✨  Ví dụ: hoodie mèo, bag, car...",
)

counter = series_counter()

if not search_query:
    total = len(list_images(IMAGE_FOLDER))
    st.markdown(
        f"""
<div class="stats">
  <div class="stat"><b>{total}</b><span>Ảnh trong kho</span></div>
  <div class="stat"><b>{len(counter)}</b><span>Bộ sưu tập</span></div>
  <div class="stat"><b>⚡</b><span>Tìm tức thì</span></div>
</div>
""",
        unsafe_allow_html=True,
    )
    suggestions = [w for w, c in counter.most_common(6) if c >= 2]
    if suggestions:
        st.caption("✨ Gợi ý tìm nhanh")
        cols = st.columns(3)
        for i, s in enumerate(suggestions):
            cols[i % 3].button(s, key=f"sg_{i}", on_click=set_query, args=(s,))

# ---------- KẾT QUẢ ----------
if search_query:
    with st.spinner("✨ Đang quét kho ảnh..."):
        results = find_all_product_images(search_query)

    if results:
        st.markdown(
            f'<div class="result-bar"><span>✨ Tìm thấy <b>{len(results)}</b> ảnh phù hợp</span>'
            f'<span class="q">“{search_query}”</span></div>',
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
