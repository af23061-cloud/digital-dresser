import streamlit as st
import streamlit.components.v1 as components
import json
import random
import uuid
import base64
import os
from datetime import datetime, timezone, timedelta
from supabase import create_client, Client

# =========================================================
# ⚙️ Supabase（無料高セキュリティサーバー）の接続設定
# =========================================================
SUPABASE_URL = "https://mworbkbxtuklnzhwispl.supabase.co"
SUPABASE_KEY = "sb_publishable_0CmIyREBJ4V0OmIeg-gs3g_-BWwvGBq"

@st.cache_resource
def init_supabase() -> Client:
    try:
        return create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception:
        return None

supabase = init_supabase()

# =========================================================
# ⚙️ ページ基本設定
# =========================================================
st.set_page_config(
    page_title="コスメチェック",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# =========================================================
# 📱 スマホ本体（LocalStorage）にIDを永久保存・自動復元する仕組み
# =========================================================
# URLにuidがない場合、スマホ本体(localStorage)から保存済みIDを探し、なければ新規発行して保存
url_uid = st.query_params.get("uid", "")
new_generated_uid = str(uuid.uuid4())[:8]

components.html(f"""
<script>
(function() {{
    const STORAGE_KEY = "cosme_check_permanent_uid";
    const urlParams = new URLSearchParams(window.parent.location.search);
    let urlUid = urlParams.get("uid");
    let savedUid = null;

    try {{
        savedUid = window.parent.localStorage.getItem(STORAGE_KEY);
    }} catch (e) {{
        try {{ savedUid = localStorage.getItem(STORAGE_KEY); }} catch (e2) {{}}
    }}

    if (urlUid && urlUid.length >= 4) {{
        // URLにuidがある場合はスマホ本体にも記憶させる
        if (savedUid !== urlUid) {{
            try {{ window.parent.localStorage.setItem(STORAGE_KEY, urlUid); }} catch (e) {{}}
            try {{ localStorage.setItem(STORAGE_KEY, urlUid); }} catch (e) {{}}
        }}
    }} else {{
        // ホーム画面起動などでURLにuidがない場合、スマホ本体のIDを復元（なければ新規発行）
        let targetUid = (savedUid && savedUid.length >= 4) ? savedUid : "{new_generated_uid}";
        try {{ window.parent.localStorage.setItem(STORAGE_KEY, targetUid); }} catch (e) {{}}
        try {{ localStorage.setItem(STORAGE_KEY, targetUid); }} catch (e) {{}}

        urlParams.set("uid", targetUid);
        const newUrl = window.parent.location.pathname + "?" + urlParams.toString();
        window.parent.location.replace(newUrl);
    }}
}})();
</script>
""", height=0, width=0)

# URLにuidがまだ付与されていない初回リダイレクト待機中は読み込み表示にしてデータ上書きを防ぐ
if not url_uid:
    st.markdown("<div style='text-align:center; padding-top:120px; color:#8A6B94; font-weight:bold;'>✨ データを読み込んでいます...</div>", unsafe_allow_html=True)
    st.stop()

device_uid = url_uid

# =========================================================
# 🖼️ ローカルPNG画像をBase64変換してHTMLヘッダーに埋め込む関数
# =========================================================
@st.cache_data
def get_base64_image(image_path: str) -> str:
    target_lower = image_path.lower()
    for fname in os.listdir("."):
        if fname.lower() == target_lower and os.path.isfile(fname):
            with open(fname, "rb") as img_file:
                return base64.b64encode(img_file.read()).decode("utf-8")
    return ""

def render_yumekawa_header(badge_text: str, title_html: str, subtitle_text: str, img_filename: str, extra_chip: str = ""):
    img_b64 = get_base64_image(img_filename)
    img_tag = f'<img src="data:image/png;base64,{img_b64}" class="yk-header-char" alt="character">' if img_b64 else ""
    chip_html = f'<div class="yk-header-chip">{extra_chip}</div>' if extra_chip else ""

    header_html = (
        f'<div class="yk-header-card">'
        f'<div class="yk-sparkle s1">✦</div>'
        f'<div class="yk-sparkle s2">✧</div>'
        f'<div class="yk-sparkle s3">✦</div>'
        f'<div class="yk-header-text">'
        f'<div class="yk-header-badge">{badge_text}</div>'
        f'<div class="yk-header-title">{title_html}</div>'
        f'<div class="yk-header-sub">{subtitle_text}</div>'
        f'{chip_html}'
        f'</div>'
        f'{img_tag}'
        f'</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)

# =========================================================
# 🎨 ゆめかわCSSカスタマイズ（PC・スマホ共通）
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@400;500;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'M PLUS Rounded 1c', 'Hiragino Maru Gothic ProN', sans-serif !important;
}

.stApp {
    background: linear-gradient(180deg, #F6EBFF 0%, #FCEBF6 45%, #FFF4F9 100%) !important;
    background-attachment: fixed !important;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}
footer {
    visibility: hidden !important;
}

.block-container {
    padding-top: 1.2rem !important;
    padding-bottom: 115px !important;
    max-width: 520px !important;
}

/* キャラクター入りグラデーションヘッダーカード */
.yk-header-card {
    position: relative;
    background: linear-gradient(135deg, #EAD8FF 0%, #FAD6EC 55%, #FFE7F3 100%);
    border-radius: 24px;
    padding: 20px 18px;
    min-height: 162px;
    margin-bottom: 16px;
    border: 2px solid rgba(255, 255, 255, 0.85);
    box-shadow: 0 8px 24px rgba(196, 145, 215, 0.22);
    overflow: hidden;
    display: flex;
    align-items: center;
}

.yk-header-text {
    position: relative;
    z-index: 2;
    max-width: 58%;
}

.yk-header-badge {
    font-size: 13px;
    font-weight: 700;
    color: #6B537A;
    margin-bottom: 2px;
}

.yk-header-title {
    font-size: 24px;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1.25;
    letter-spacing: 0.02em;
    text-shadow:
        -1.5px -1.5px 0 #B987D6,
         1.5px -1.5px 0 #B987D6,
        -1.5px  1.5px 0 #B987D6,
         1.5px  1.5px 0 #B987D6,
         0px    3px   8px rgba(185, 135, 214, 0.45);
    margin-bottom: 6px;
}

.yk-header-title span.pink-accent {
    color: #FF6B9D;
    text-shadow:
        -1.5px -1.5px 0 #FFFFFF,
         1.5px -1.5px 0 #FFFFFF,
        -1.5px  1.5px 0 #FFFFFF,
         1.5px  1.5px 0 #FFFFFF,
         0px    3px   8px rgba(255, 107, 157, 0.35);
}

.yk-header-sub {
    font-size: 12px;
    font-weight: 700;
    color: #5C4968;
    line-height: 1.4;
}

.yk-header-chip {
    display: inline-block;
    margin-top: 8px;
    background: rgba(255, 255, 255, 0.85);
    color: #7D5A94;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    border: 1px solid rgba(214, 174, 235, 0.6);
}

.yk-header-char {
    position: absolute;
    right: -4px;
    bottom: -8px;
    height: 175px;
    width: auto;
    object-fit: contain;
    z-index: 1;
    pointer-events: none;
    filter: drop-shadow(0 4px 10px rgba(165, 115, 190, 0.25));
}

.yk-sparkle {
    position: absolute;
    color: #FFFFFF;
    opacity: 0.85;
    pointer-events: none;
    z-index: 1;
}
.yk-sparkle.s1 { top: 12px; left: 48%; font-size: 16px; }
.yk-sparkle.s2 { bottom: 16px; left: 42%; font-size: 12px; color: #FFF5B8; }
.yk-sparkle.s3 { top: 22px; right: 38%; font-size: 14px; color: #FFF5B8; }

/* カード・ボタン・入力フォーム */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255, 255, 255, 0.88) !important;
    border-radius: 20px !important;
    border: 1.5px solid #F3D9EE !important;
    box-shadow: 0 6px 18px rgba(212, 165, 215, 0.14) !important;
    padding: 14px 16px !important;
}

.stButton > button {
    border-radius: 999px !important;
    border: 1.5px solid #F5C2DC !important;
    background: linear-gradient(135deg, #FFFFFF 0%, #FFF0F7 100%) !important;
    color: #7A4B78 !important;
    font-weight: 700 !important;
    padding: 0.45rem 1.1rem !important;
    box-shadow: 0 3px 10px rgba(235, 155, 198, 0.22) !important;
    transition: all 0.18s ease !important;
}
.stButton > button:hover {
    border-color: #FF85B3 !important;
    background: linear-gradient(135deg, #FFF2F8 0%, #FFE0EF 100%) !important;
    color: #D94884 !important;
    transform: translateY(-1px);
}

.stButton > button[kind="primary"] {
    width: 100% !important;
    background: linear-gradient(135deg, #FF9EC4 0%, #FF77AE 100%) !important;
    border: 2px solid #FFFFFF !important;
    color: #FFFFFF !important;
    font-size: 16px !important;
    padding: 0.6rem 1.2rem !important;
    box-shadow: 0 6px 16px rgba(255, 119, 174, 0.38) !important;
}
.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #FF8AB8 0%, #FF61A0 100%) !important;
    color: #FFFFFF !important;
}

div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    border-radius: 14px !important;
    border: 1.5px solid #EAD1EC !important;
    background-color: #FFFFFF !important;
}

div[data-testid="stAlert"] {
    border-radius: 18px !important;
    border: 1.5px solid #F2D5EE !important;
    background: rgba(255, 255, 255, 0.85) !important;
    color: #5C4366 !important;
}

.yk-streak-banner {
    background: linear-gradient(90deg, #FFF5FA 0%, #F7ECFF 50%, #FFF5FA 100%);
    border: 1.5px solid #F4C8E4;
    border-radius: 999px;
    padding: 9px 16px;
    text-align: center;
    font-weight: 800;
    font-size: 14.5px;
    color: #6B4978;
    margin-bottom: 14px;
    box-shadow: 0 4px 12px rgba(215, 165, 220, 0.16);
}
.yk-streak-banner span {
    color: #FF5E99;
}

/* 画面下部に常時固定される4タブ（スマホでも絶対横4列固定） */
div[data-testid="stElementContainer"]:has(#yk-bottom-nav-anchor) + div[data-testid="stHorizontalBlock"],
div[data-testid="stMarkdown"]:has(#yk-bottom-nav-anchor) ~ div[data-testid="stHorizontalBlock"]:last-of-type {
    position: fixed !important;
    bottom: 0 !important;
    left: 50% !important;
    transform: translateX(-50%) !important;
    width: 100% !important;
    max-width: 520px !important;
    background: rgba(255, 255, 255, 0.98) !important;
    backdrop-filter: blur(12px) !important;
    border-top: 2px solid #F5D5EC !important;
    border-radius: 20px 20px 0 0 !important;
    box-shadow: 0 -4px 20px rgba(190, 140, 205, 0.25) !important;
    padding: 6px 6px 8px 6px !important;
    z-index: 999999 !important;
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    justify-content: space-between !important;
    align-items: stretch !important;
    gap: 4px !important;
}

div[data-testid="stElementContainer"]:has(#yk-bottom-nav-anchor) + div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"],
div[data-testid="stMarkdown"]:has(#yk-bottom-nav-anchor) ~ div[data-testid="stHorizontalBlock"]:last-of-type > div[data-testid="stColumn"] {
    flex: 1 1 25% !important;
    width: 25% !important;
    max-width: 25% !important;
    min-width: 0 !important;
}

div[data-testid="stElementContainer"]:has(#yk-bottom-nav-anchor) + div[data-testid="stHorizontalBlock"] button,
div[data-testid="stMarkdown"]:has(#yk-bottom-nav-anchor) ~ div[data-testid="stHorizontalBlock"]:last-of-type button {
    width: 100% !important;
    min-height: 48px !important;
    padding: 4px 1px !important;
    border-radius: 12px !important;
    border: none !important;
    background: transparent !important;
    box-shadow: none !important;
    font-size: 10.5px !important;
    font-weight: 700 !important;
    line-height: 1.25 !important;
    white-space: pre-line !important;
    color: #8A7694 !important;
}

div[data-testid="stElementContainer"]:has(#yk-bottom-nav-anchor) + div[data-testid="stHorizontalBlock"] button p,
div[data-testid="stMarkdown"]:has(#yk-bottom-nav-anchor) ~ div[data-testid="stHorizontalBlock"]:last-of-type button p {
    font-size: 10.5px !important;
    line-height: 1.25 !important;
    margin: 0 !important;
    white-space: pre-line !important;
}

div[data-testid="stElementContainer"]:has(#yk-bottom-nav-anchor) + div[data-testid="stHorizontalBlock"] button[kind="primary"],
div[data-testid="stMarkdown"]:has(#yk-bottom-nav-anchor) ~ div[data-testid="stHorizontalBlock"]:last-of-type button[kind="primary"] {
    background: linear-gradient(180deg, #FFE4F1 0%, #FFF5FA 100%) !important;
    color: #E84A8A !important;
    border-top: 3px solid #FF77AE !important;
    border-radius: 12px !important;
    box-shadow: none !important;
}

/* パーソナルカラー診断ポップアップ用グリッド調整 */
div[data-testid="stDialog"] [data-testid="stHorizontalBlock"] {
    display: grid !important;
    grid-template-columns: repeat(5, 1fr) !important;
    gap: 4px !important;
}
div[data-testid="stDialog"] [data-testid="stColumn"] {
    width: 100% !important;
    min-width: 0 !important;
}
div[data-testid="stDialog"] [data-testid="stHorizontalBlock"] button {
    padding: 2px 0px !important;
    font-size: 10px !important;
    min-height: 24px !important;
    width: 100% !important;
}
div[data-testid="stDialog"] button[aria-label="Close"] {
    position: absolute !important;
    top: 12px !important;
    right: 12px !important;
    width: 32px !important;
    height: 32px !important;
    min-height: 32px !important;
    padding: 0 !important;
    z-index: 999 !important;
}
div[data-testid="stDialog"] [data-testid="stDialogHeader"],
div[data-testid="stDialog"] h1,
div[data-testid="stDialog"] h2,
div[data-testid="stDialog"] h3 {
    padding-right: 40px !important;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 📦 状態管理（Session State）の初期化
# =========================================================
if "current_tab" not in st.session_state:
    st.session_state.current_tab = "🏠 ホーム"

if "color_type" not in st.session_state: st.session_state.color_type = None
if "skin_condition" not in st.session_state: st.session_state.skin_condition = None
if "cosmetic_items" not in st.session_state: st.session_state.cosmetic_items = []
if "quiz_total_answered" not in st.session_state: st.session_state.quiz_total_answered = 0
if "quiz_total_correct" not in st.session_state: st.session_state.quiz_total_correct = 0
if "article_views" not in st.session_state: st.session_state.article_views = 0
if "streak_days" not in st.session_state: st.session_state.streak_days = 0
if "last_quiz_completed_date" not in st.session_state: st.session_state.last_quiz_completed_date = None

# 今日のクイズ進捗もSessionState＋Supabaseで永久保存
if "daily_quiz_date" not in st.session_state: st.session_state.daily_quiz_date = ""
if "daily_quiz_idx" not in st.session_state: st.session_state.daily_quiz_idx = 0
if "daily_quiz_score" not in st.session_state: st.session_state.daily_quiz_score = 0

JST = timezone(timedelta(hours=+9), 'JST')
today_jst_str = datetime.now(JST).strftime("%Y-%m-%d")

# =========================================================
# 💾 メアド不要の自動保存・自動復元関数（Supabase完全同期）
# =========================================================
def load_user_data(uid):
    if not supabase:
        return
    try:
        res = supabase.table("user_data").select("*").eq("uid", uid).execute()
        if res.data:
            data = res.data[0]
            st.session_state.cosmetic_items = data.get("cosmetic_items") or []
            st.session_state.streak_days = data.get("streak_days") or 0
            st.session_state.quiz_total_answered = data.get("quiz_total_answered") or 0
            st.session_state.quiz_total_correct = data.get("quiz_total_correct") or 0
            st.session_state.article_views = data.get("article_views") or 0
            st.session_state.last_quiz_completed_date = data.get("last_quiz_completed_date")
            st.session_state.color_type = data.get("color_type")
            st.session_state.skin_condition = data.get("skin_condition")

            # 保存されていた今日のクイズ進捗を復元（日付が変わっていたらリセット）
            saved_q_date = data.get("daily_quiz_date") or ""
            if saved_q_date == today_jst_str:
                st.session_state.daily_quiz_date = today_jst_str
                st.session_state.daily_quiz_idx = data.get("daily_quiz_idx") or 0
                st.session_state.daily_quiz_score = data.get("daily_quiz_score") or 0
            else:
                st.session_state.daily_quiz_date = today_jst_str
                st.session_state.daily_quiz_idx = 0
                st.session_state.daily_quiz_score = 0
        else:
            st.session_state.daily_quiz_date = today_jst_str
            st.session_state.daily_quiz_idx = 0
            st.session_state.daily_quiz_score = 0
    except Exception:
        pass

def save_user_data(uid):
    if not supabase:
        return
    try:
        payload = {
            "uid": uid,
            "cosmetic_items": st.session_state.cosmetic_items,
            "streak_days": st.session_state.streak_days,
            "quiz_total_answered": st.session_state.quiz_total_answered,
            "quiz_total_correct": st.session_state.quiz_total_correct,
            "article_views": st.session_state.article_views,
            "last_quiz_completed_date": st.session_state.last_quiz_completed_date,
            "color_type": st.session_state.color_type,
            "skin_condition": st.session_state.skin_condition,
            "daily_quiz_date": st.session_state.daily_quiz_date,
            "daily_quiz_idx": st.session_state.daily_quiz_idx,
            "daily_quiz_score": st.session_state.daily_quiz_score
        }
        supabase.table("user_data").upsert(payload).execute()
    except Exception:
        # 万が一Supabaseに daily_quiz_* カラムがまだない場合でも基本データは確実に保存するフォールバック
        try:
            fallback_payload = {
                "uid": uid,
                "cosmetic_items": st.session_state.cosmetic_items,
                "streak_days": st.session_state.streak_days,
                "quiz_total_answered": st.session_state.quiz_total_answered,
                "quiz_total_correct": st.session_state.quiz_total_correct,
                "article_views": st.session_state.article_views,
                "last_quiz_completed_date": st.session_state.last_quiz_completed_date,
                "color_type": st.session_state.color_type,
                "skin_condition": st.session_state.skin_condition
            }
            supabase.table("user_data").upsert(fallback_payload).execute()
        except Exception:
            pass

if st.session_state.get("loaded_uid") != device_uid:
    load_user_data(device_uid)
    st.session_state.loaded_uid = device_uid

# 日付跨ぎチェック
if st.session_state.daily_quiz_date != today_jst_str:
    st.session_state.daily_quiz_date = today_jst_str
    st.session_state.daily_quiz_idx = 0
    st.session_state.daily_quiz_score = 0

CATEGORIES = ['下地', 'コンシーラー', 'ファンデーション', 'パウダー', 'チーク', 'ハイライト', 'アイブロウ', '眉マスカラ', 'アイシャドウ', 'マスカラ', 'アイライナー', 'リップ', 'ノーズシャドウ', 'その他']
COLOR_TONES = ["赤系", "ピンク系", "オレンジ系", "コーラル系", "ベージュ系", "ブラウン系", "その他"]

ARTICLE_CONTENTS = {
    "🌸 イエベとブルベ": """
### 🌸 イエローベースとブルーベース（パーソナルカラー基礎）

パーソナルカラーとは、その人の生まれ持った肌・髪・瞳の色と調和する「似合う色」のことです。

- **イエローベース（イエベ）**: 黄みがかった肌に調和する、温かみのある色調。
  - **イエベ春（Spring）**: 明るく華やかなコーラルピンク、アプリコット、ゴールド系。
  - **イエベ秋（Autumn）**: 深みのあるシックなブラウン、テラコッタ、マスタード系。
- **ブルーベース（ブルベ）**: 青みがかった肌に調和する、涼しげでクリアな色調。
  - **ブルベ夏（Summer）**: 柔らかくスモーキーなラベンダー、ローズピンク、ベビーピンク系。
  - **ブルベ冬（Winter）**: はっきりした鮮やかな真紅、ロイヤルブルー、ピュアホワイト。

---
📚 **参考・監修元**: 日本パーソナルカラー協会 / 日本化粧品検定協会 公式テキスト
""",
    "💧 肌質の違い": """
### 💧 4つの基本肌質とその特徴

肌の水分量と皮脂量のバランスによって、肌質は大きく4つに分類されます。

1. **普通肌（ノーマル肌）**: 水分量が多く、皮脂量が少ない理想的な状態。バリア機能も安定。
2. **脂性肌（オイリー肌）**: 水分量・皮脂量ともに多い状態。ベタつきや毛穴の詰まりが生じやすい。
3. **乾燥肌（ドライ肌）**: 水分量・皮脂量ともに少ない状態。突っ張り感やかさつきが出やすい。
4. **混合肌（コンビネーション肌）**: Tゾーンは皮脂が多くベタつくが、Uゾーンは乾燥する状態。

---
📚 **参考・監修元**: 日本化粧品検定協会 公式テキスト（スキンケアの基礎知識）
""",
    "🧴 スキンケア基礎知識": """
### 🧴 正しいスキンケアの順番と役割

正しい順番でケアすることで、化粧品の美容成分を最大限に活かします。

1. **クレンジング・洗顔**: 汚れやメイクを落とし、肌をクリアにする。
2. **化粧水**: 角質層に水分を与え、後から使う美容液の浸透を高める。
3. **美容液（セラム）**: 美白や保湿、エイジングケアなど特定の目的に応じた集中ケア。
4. **乳液・クリーム**: 水分が蒸発しないよう油分で蓋をし、バリア機能をサポートする。

---
📚 **参考・監修元**: 日本化粧品検定協会 公式テキスト
""",
    "🧪 化粧品成分の基礎": """
### 🧪 注目すべき代表的美容成分

- **ヒアルロン酸**: 優れた保水力を持ち、肌表面の乾燥を防ぐ。
- **セラミド**: 角質層の細胞間脂質を満たし、バリア機能を維持する必須成分。
- **ビタミンC誘導体**: 毛穴の引き締め、美白効果、抗酸化作用が期待できる。
- **レチノール（ビタミンA）**: ターンオーバーを促進し、ハリ・シワ改善をサポートする。

---
📚 **参考・監修元**: 日本化粧品検定協会 / 日本美容皮膚科学会 ガイドライン
""",
    "☀️ 紫外線と日焼け止め": """
### ☀️ UVカットの表示規則（SPFとPA）

- **SPF（Sun Protection Factor）**: UV-B（肌に炎症を起こし赤くする波長）を防ぐ効果の指標。数字が大きいほど防止効果が高い。
- **PA（Protection Grade of UVA）**: UV-A（肌の奥まで届きシワやたるみの原因となる波長）を防ぐ効果の指標。`+` 〜 `++++` の4段階で表示。

---
📚 **参考・監修元**: 日本化粧品工業連合会（日粧工）基準
"""
}

# =========================================================
# 🏠 ホーム画面
# =========================================================
if st.session_state.current_tab == "🏠 ホーム":
    render_yumekawa_header(
        badge_text="こんにちは 👋",
        title_html='コスメ<span class="pink-accent">チェック</span>',
        subtitle_text="買う前に後悔を防ごう ✨",
        img_filename="girl_home.png"
    )

    with st.container(border=True):
        st.markdown("#### 🛍️ コスメを登録")
        st.caption("持っているコスメを登録して管理しましょう")
        if st.button("今すぐ登録する ➡️"):
            st.session_state.current_tab = "📝 登録する"
            st.rerun()

    st.info("💰 **今日のヒント**\n\n衝動買いの前に、まず手持ちをチェック！")

    st.markdown("##### 🎀 登録済みのコスメ")
    if st.session_state.cosmetic_items:
        cols_item = st.columns(min(len(st.session_state.cosmetic_items), 3))
        for idx, item in enumerate(st.session_state.cosmetic_items[-3:]):
            with cols_item[idx]:
                with st.container(border=True):
                    st.caption(item["brand"] if item["brand"] else "ブランド未設定")
                    st.markdown(f"**{item['name']}**")
                    st.caption(f"🎨 {item['tone']}")
    else:
        with st.container(border=True):
            st.caption("まだ登録されたコスメはありません。「登録する」タブから追加してみましょう！✨")

# =========================================================
# 📝 登録する画面
# =========================================================
elif st.session_state.current_tab == "📝 登録する":
    render_yumekawa_header(
        badge_text="My Dresser 💖",
        title_html='コスメを<span class="pink-accent">登録する</span>',
        subtitle_text="持っているコスメや購入したコスメ情報を登録しましょう",
        img_filename="girl_register.png"
    )

    with st.container(border=True):
        st.markdown("##### 📝 コスメ情報の入力")

        in_name = st.text_input("商品名 *", placeholder="例：ジューシーラスティングティント")
        in_brand = st.text_input("ブランド", placeholder="例：rom&nd")

        col_a, col_b = st.columns(2)
        with col_a:
            in_cat = st.selectbox("カテゴリ *", CATEGORIES)
        with col_b:
            in_tone = st.selectbox("色味 *", COLOR_TONES)

        st.write("")
        if st.button("➕ 登録する", type="primary"):
            if not in_name:
                st.error("商品名を入力してください！")
            else:
                new_item = {"name": in_name, "brand": in_brand, "cat": in_cat, "tone": in_tone}
                st.session_state.cosmetic_items.append(new_item)
                save_user_data(device_uid)
                st.balloons()
                st.success(f"🎉 「{in_name}」を登録しました！")

# =========================================================
# 📖 学ぶ画面（教科書風記事 ＆ ランダム出題クイズ）
# =========================================================
elif st.session_state.current_tab == "📖 学ぶ":
    render_yumekawa_header(
        badge_text="Beauty Lesson 📚",
        title_html='美容を<span class="pink-accent">学ぶ</span>',
        subtitle_text="正しい知識で、賢くかわいくなろう ✨",
        img_filename="girl_learn.png"
    )

    st.markdown(
        f'<div class="yk-streak-banner">🔥 継続学習 <span>{st.session_state.streak_days}日目！</span></div>',
        unsafe_allow_html=True
    )

    @st.dialog("📖 教科書で学ぶ")
    def open_article_modal(title):
        st.markdown(ARTICLE_CONTENTS.get(title, "該当する解説記事が見つかりません。"))
        if st.button("閉じる・学習完了"):
            st.session_state.article_views += 1
            save_user_data(device_uid)
            st.toast("閲覧数をカウントしました！")
            st.rerun()

    st.markdown("##### 📖 教科書で学ぶ")
    articles = [
        ("🌸 イエベとブルベ", "約1分"),
        ("💧 肌質の違い", "約2分"),
        ("🧴 スキンケア基礎知識", "約1分"),
        ("🧪 化粧品成分の基礎", "約2分"),
        ("☀️ 紫外線と日焼け止め", "約1分")
    ]
    for title, duration in articles:
        with st.container(border=True):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"**{title}**")
            with col2:
                if st.button("読む", key=f"read_{title}"):
                    open_article_modal(title)

    st.write("")
    st.markdown("##### 🏆 理解度チェッククイズ（1日10問・毎日24時更新）")

    try:
        with open("quizzes.json", "r", encoding="utf-8") as f:
            all_quizzes = json.load(f)
    except FileNotFoundError:
        st.error("quizzes.json が見つかりません。")
        all_quizzes = []

    if all_quizzes:
        seed_str = f"{device_uid}_{today_jst_str}"
        rng = random.Random(seed_str)

        sample_count = min(10, len(all_quizzes))
        daily_quizzes = rng.sample(all_quizzes, sample_count)

        idx = st.session_state.daily_quiz_idx
        current_score = st.session_state.daily_quiz_score

        if "user_answer" not in st.session_state:
            st.session_state.user_answer = None

        with st.container(border=True):
            if idx < len(daily_quizzes):
                q = daily_quizzes[idx]
                st.progress((idx + 1) / len(daily_quizzes))
                st.caption(f"📅 {today_jst_str} のチャレンジ ｜ 第 {idx + 1} 問 / 全 {len(daily_quizzes)} 問")
                st.subheader(q["question"])

                for i, option in enumerate(q["options"]):
                    if st.button(option, key=f"q_{today_jst_str}_{idx}_opt_{i}"):
                        st.session_state.user_answer = i

                if st.session_state.user_answer is not None:
                    ans = st.session_state.user_answer
                    is_correct = (ans == q["answer"])

                    if is_correct:
                        st.success("🎉 正解！")
                    else:
                        st.error(f"❌ 不正解… （正解: {q['options'][q['answer']]})")

                    st.info(f"💡 解説: {q['explanation']}\n\n📚 参考：日本化粧品検定協会 公式テキスト / 日本パーソナルカラー協会")

                    if st.button("次の問題へ ➡️", key=f"next_{today_jst_str}_{idx}"):
                        st.session_state.quiz_total_answered += 1
                        if is_correct:
                            st.session_state.quiz_total_correct += 1
                            st.session_state.daily_quiz_score += 1

                        st.session_state.daily_quiz_idx += 1
                        st.session_state.daily_quiz_date = today_jst_str
                        st.session_state.user_answer = None
                        save_user_data(device_uid)
                        st.rerun()

            else:
                if st.session_state.last_quiz_completed_date != today_jst_str:
                    st.session_state.streak_days += 1
                    st.session_state.last_quiz_completed_date = today_jst_str
                    save_user_data(device_uid)
                    st.balloons()

                st.success(f"🎉 **今日はもう終わりだよ！また明日挑戦してね！**\n\n本日の成績：**{len(daily_quizzes)} 問中 {current_score} 問 正解！**\n\n（毎日24時に新しい10問に更新されます ✨）")

# =========================================================
# 👤 マイページ画面（マイデータ ＆ 各種診断）
# =========================================================
elif st.session_state.current_tab == "👤 マイページ":
    render_yumekawa_header(
        badge_text="Profile & Check 📊",
        title_html='マイ<span class="pink-accent">ページ</span>',
        subtitle_text="プロフィール ＆ 各種診断",
        img_filename="girl_mypage.png",
        extra_chip=f"ID: {device_uid}"
    )

    if st.session_state.quiz_total_answered > 0:
        accuracy = round((st.session_state.quiz_total_correct / st.session_state.quiz_total_answered) * 100)
    else:
        accuracy = 0

    with st.container(border=True):
        st.markdown("📊 **マイデータ**")
        c1, c2 = st.columns(2)
        with c1:
            st.metric("登録コスメ数", f"{len(st.session_state.cosmetic_items)} 個")
            st.metric("クイズ回答数", f"{st.session_state.quiz_total_answered} 回")
        with c2:
            st.metric("学習閲覧数", f"{st.session_state.article_views} 回")
            st.metric("クイズ正解率", f"{accuracy} %")
            st.metric("継続学習日数", f"{st.session_state.streak_days} 日")

    # 🌸 パーソナルカラー診断ダイアログ
    @st.dialog("🌸 パーソナルカラー診断（カラータイル方式）")
    def open_color_diag():
        st.caption("自分のお肌や各パーツに最も近い色タイル（各30色）の下にある「選択」ボタンを押してね")

        @st.fragment
        def render_diag_content():
            def draw_tile_with_button_grid(title, tiles_matrix, session_key, prefix_key):
                flat_tiles = [c for row in tiles_matrix for c in row]
                if session_key not in st.session_state:
                    st.session_state[session_key] = flat_tiles[0]

                st.write(title)

                for row_idx, row in enumerate(tiles_matrix):
                    cols = st.columns(5)
                    for col_idx, color in enumerate(row):
                        with cols[col_idx]:
                            is_selected = (st.session_state[session_key] == color)
                            border_css = "4px solid #000000" if is_selected else "1px solid #E0E0E0"
                            shadow_css = "0 3px 8px rgba(0,0,0,0.4)" if is_selected else "none"

                            st.markdown(
                                f'<div style="background-color:{color};width:100%;aspect-ratio:1/1;border-radius:10px;border:{border_css};box-shadow:{shadow_css};box-sizing:border-box;margin-bottom:4px;"></div>',
                                unsafe_allow_html=True
                            )

                            if st.button("選択", key=f"{prefix_key}_{row_idx}_{col_idx}"):
                                st.session_state[session_key] = color

            skin_tiles = [
                ["#FFEFE8", "#FFE5D9", "#FFD7C2", "#F0C2A8", "#D9A07E"],
                ["#FFF5EB", "#FDE8D7", "#F5D2B8", "#E0B392", "#C68E65"],
                ["#FAF0E6", "#EEDCC8", "#D4B896", "#B89670", "#987248"],
                ["#FDF3E7", "#F5E1C8", "#DBBC96", "#BA956C", "#946E45"],
                ["#E8D3C3", "#D2B29B", "#B38C72", "#8C634B", "#66422D"],
                ["#CDB09C", "#B08D75", "#8C6A52", "#664731", "#422B1B"]
            ]
            draw_tile_with_button_grid("1. 自分の「素肌の色」に一番近い色を選んでね", skin_tiles, "selected_skin_tile", "skin_btn")

            st.write("---")

            vein_tiles = [
                ["#2B2D42", "#3A3D5E", "#494D7A", "#585D96", "#676EB2"],
                ["#1D3557", "#2A4A75", "#376093", "#4475B1", "#518BCF"],
                ["#1B4332", "#2B5A44", "#3B7256", "#4B8968", "#5BA17A"],
                ["#2D5A27", "#3E7437", "#4F8E47", "#60A857", "#71C267"],
                ["#3A5A40", "#4F6F52", "#648464", "#799976", "#8EAE88"],
                ["#4F5D2F", "#62733C", "#758949", "#889F56", "#9BB563"]
            ]
            draw_tile_with_button_grid("2. 手首の裏の「血管の色」に一番近い色を選んでね", vein_tiles, "selected_vein_tile", "vein_btn")

            st.write("---")

            sclera_tiles = [
                ["#FFFFFF", "#FAF8F5", "#F5F0EB", "#EFE8E0", "#EAE0D5"],
                ["#FFFDF0", "#FFF9E6", "#FFF5DC", "#FFF1D2", "#FFEDC8"],
                ["#FDF6E3", "#FBF0D9", "#F9EACF", "#F7E4C5", "#F5DEBB"],
                ["#F8F9FA", "#F1F3F5", "#E9ECEF", "#DEE2E6", "#CED4DA"],
                ["#F0F4F8", "#E1E8ED", "#D2DCDE", "#C3D0CE", "#B4C4BF"],
                ["#E8EFF5", "#D9E3ED", "#CAD7E5", "#BBCBDD", "#ACBFD5"]
            ]
            draw_tile_with_button_grid("3. 自分の「白目の色み」に一番近い色を選んでね", sclera_tiles, "selected_sclera_tile", "sclera_btn")

            st.write("---")

            lip_tiles = [
                ["#FFB7B2", "#FF9E99", "#FF8580", "#FF6B66", "#FF524D"],
                ["#E07A5F", "#D6684C", "#CC5639", "#C24426", "#B83213"],
                ["#F4A261", "#E79150", "#DA803F", "#CD6F2E", "#C05E1D"],
                ["#FFB3C6", "#FF8FAB", "#FB6F92", "#E05780", "#B9375E"],
                ["#D88C9A", "#C27885", "#AC6470", "#96505B", "#803C46"],
                ["#9B111E", "#8B0000", "#7A0016", "#6A000F", "#590008"]
            ]
            draw_tile_with_button_grid("4. 素の「唇の色」に一番近い色を選んでね", lip_tiles, "selected_lip_tile", "lip_btn")

            st.write("")

            if st.button("診断結果を見る", key="btn_submit_color_diag"):
                ye_score = 0
                bl_score = 0

                flat_vein = [c for row in vein_tiles for c in row]
                flat_sclera = [c for row in sclera_tiles for c in row]
                flat_lip = [c for row in lip_tiles for c in row]

                if st.session_state.selected_vein_tile in flat_vein[15:]: ye_score += 2
                else: bl_score += 2

                if st.session_state.selected_sclera_tile in flat_sclera[5:15]: ye_score += 2
                else: bl_score += 2

                if st.session_state.selected_lip_tile in flat_lip[0:15]: ye_score += 2
                else: bl_score += 2

                st.session_state.color_type = "イエローベース（イエベ）" if ye_score >= bl_score else "ブルーベース（ブルベ）"
                save_user_data(device_uid)
                st.success("カラータイル診断が完了しました！")
                st.rerun()

        render_diag_content()

    # 🧴 肌質診断ダイアログ（10問）
    @st.dialog("🧴 肌質診断 (10問)")
    def open_skin_diag():
        st.caption("普段のお肌の状態を選んでね！")
        s1 = st.radio("1. 洗顔したあと、すぐ肌がつっぱる感じがする？", ["すごく感じる", "たまに・部分的に感じる", "全然感じない"], key="skin_s1")
        s2 = st.radio("2. おでこや鼻（Tゾーン）のテカリやベタつきは？", ["すごく気になる", "夕方になると気になる", "あまり気にならない"], key="skin_s2")
        s3 = st.radio("3. ほっぺや口の周り（Uゾーン）のカサつきは？", ["カサつきやすい", "ちょうどいい", "ベタつきやすい"], key="skin_s3")
        s4 = st.radio("4. 鼻やほっぺの毛穴のポツポツ・開きは気になる？", ["すごく気になる", "たまに気になる", "気にならない"], key="skin_s4")
        s5 = st.radio("5. メイクや日焼け止めが崩れる理由は？", ["ドロドロ・テカリで崩れる", "カサカサ・粉っぽくて崩れる", "どっちもある"], key="skin_s5")
        s6 = st.radio("6. 学校や出先であぶらとり紙やティッシュオフを使う？", ["よく使う", "たまに使う", "ほとんど使わない"], key="skin_s6")
        s7 = st.radio("7. 肌の表面はテカるのに、内側はつっぱる感じがある？", ["よくある（インナードライ）", "あまりない"], key="skin_s7")
        s8 = st.radio("8. 季節（夏や冬）によって肌の状態は変わる？", ["季節によって全然ちがう", "年中あまり変わらない"], key="skin_s8")
        s9 = st.radio("9. スキンケアで塗るならどんな使い心地が好き？", ["しっとり・もっちり", "さっぱり・ベタつかない"], key="skin_s9")
        s10 = st.radio("10. 肌があれたりカサついたりしやすい？", ["あれることが多い", "時々あれる", "ほとんどあれない"], key="skin_s10")

        if st.button("肌質判定を見る", key="btn_submit_skin_diag"):
            if "すごく感じる" in s1 and "カサつきやすい" in s3:
                st.session_state.skin_condition = "乾燥肌"
            elif "すごく気になる" in s2 and "ベタつきやすい" in s3:
                st.session_state.skin_condition = "脂性肌（オイリー肌）"
            elif "たまに・部分的に感じる" in s1 or "どっちもある" in s5:
                st.session_state.skin_condition = "混合肌"
            else:
                st.session_state.skin_condition = "普通肌"
            save_user_data(device_uid)
            st.success("肌質診断が完了しました！")
            st.rerun()

    # 1. パーソナルカラー診断カード
    with st.container(border=True):
        st.markdown("🌸 **パーソナルカラー診断（カラータイル判定）**")
        if st.session_state.color_type is None:
            st.caption("まだ診断を受けていません。カラーパレットを選択して判定します。")
            if st.button("診断を受ける", key="btn_start_color_first"):
                open_color_diag()
        else:
            st.write(f"**現在の設定：** {st.session_state.color_type}")
            if st.button("再診断する", key="btn_re_color_diag"):
                open_color_diag()

    # 2. 肌質診断カード
    with st.container(border=True):
        st.markdown("🧴 **肌質診断**")
        if st.session_state.skin_condition is None:
            st.caption("まだ肌質診断を受けていません。水分・油分バランスを測定します。")
            if st.button("肌質診断を受ける", key="btn_start_skin_first"):
                open_skin_diag()
        else:
            st.write(f"**現在の設定：** {st.session_state.skin_condition}")
            if st.button("再診断する", key="btn_re_skin_diag"):
                open_skin_diag()

# =========================================================
# 🎀 画面下固定ナビゲーションバー（4タブ構成）
# =========================================================
st.markdown('<div id="yk-bottom-nav-anchor"></div>', unsafe_allow_html=True)

nav_items = [
    ("🏠 ホーム", "🏠\nホーム"),
    ("📝 登録する", "📝\n登録する"),
    ("📖 学ぶ", "📖\n学ぶ"),
    ("👤 マイページ", "👤\nマイページ")
]
cols = st.columns(4)
for idx, (tab_id, label) in enumerate(nav_items):
    with cols[idx]:
        btn_type = "primary" if st.session_state.current_tab == tab_id else "secondary"
        if st.button(label, key=f"nav_{tab_id}", type=btn_type):
            st.session_state.current_tab = tab_id
            st.rerun()
