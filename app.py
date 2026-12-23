import base64
from pathlib import Path

import streamlit as st
from jinja2 import Environment, FileSystemLoader, select_autoescape

from db import get_full_data

BASE_DIR = Path(__file__).parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

# Заглушки для полей, которых нет в SQL
STUB_WAITING_OP = 16627
STUB_RESERVE = 560
STUB_OTHER_REGIONS_COUNT = 58


@st.cache_data(ttl=600)
def load_data():
    return get_full_data()


def img_to_data_uri(path: Path) -> str:
    if not path.exists():
        return ""
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def fmt_int(v) -> str:
    if v is None:
        return "0"
    return f"{int(v):,}".replace(",", " ")


def fmt_pct(v) -> str:
    if v is None:
        return "0"
    return f"{float(v):.1f}".rstrip("0").rstrip(".")


def build_context(row) -> dict:
    # Если данных за несколько дат — берём последнюю (самую свежую)
    date_val = row["DateGet"]
    report_date = date_val.strftime("%d.%m.%Y") if hasattr(date_val, "strftime") else str(date_val)

    total = int(row["Total"] or 0)
    altai = int(row["AltayKrai"] or 0)
    others = int(row["OthersSub"] or 0)
    womens = int(row["Womens"] or 0)
    mans = int(row["Mans"] or 0)
    over65 = int(row["Over65"] or 0)
    over75 = int(row["Over75"] or 0)
    vmp = int(row["Vmp"] or 0)

    altai_pct = row["AltayKraiPerc"]
    others_pct = row["OtherSubPerc"]
    womens_pct = row["WomensPerc"]
    mans_pct = row["MansPerc"]
    over65_pct = row["Over65Perc"]
    over75_pct = row["Over75Perc"]
    vmp_pct = row["VmpPerc"]

    # Верхняя строка: Total и AltayKrai + OthersSub
    return {
        "report_date": report_date,
        "year": date_val.year if hasattr(date_val, "year") else 2026,

        # красная сводка
        "total_all": fmt_int(0),
        "altai": fmt_int(1),
        "altai_pct": fmt_pct(2),
        "others": fmt_int(3),
        "others_pct": fmt_pct(4),
        "other_regions_count": STUB_OTHER_REGIONS_COUNT,

        # плитки
        "total_reg": fmt_int(0),
        "waiting_op": fmt_int(total),
        "waiting_vmp": fmt_int(vmp),
        "waiting_vmp_pct": fmt_pct(vmp_pct),
        "altai_reg": fmt_int(altai),
        "altai_reg_pct": fmt_pct(altai_pct),
        "others_reg": fmt_int(others),
        "others_reg_pct": fmt_pct(others_pct),

        # пол / возраст
        "womens": fmt_int(womens),
        "womens_pct": fmt_pct(womens_pct),
        "mans": fmt_int(mans),
        "mans_pct": fmt_pct(mans_pct),
        "over65": fmt_int(over65),
        "over65_pct": fmt_pct(over65_pct),
        "over75": fmt_int(over75),
        "over75_pct": fmt_pct(over75_pct),

        # оперативный резерв (заглушка)
        "reserve": fmt_int(STUB_RESERVE),
        "reserve_pct": fmt_pct(STUB_RESERVE * 100.0 / total if total else 0),

        # свидетельство
        "cert_image": img_to_data_uri(STATIC_DIR / "certificate.jpg"),
    }


def render_dashboard(context: dict) -> str:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = env.get_template("registr_html.html")
    return template.render(**context)


st.set_page_config(layout="wide")
# st.title("Мониторинг Регистра ФЦТОЭ")

try:
    df = load_data()
except Exception as e:
    st.error(f"Ошибка загрузки данных: {e}")
    st.stop()

if df.empty:
    st.warning("Данные пусты.")
    st.stop()

# Берём последнюю запись (если в таблице несколько дат)
df = df.sort_values("DateGet")
row = df.iloc[-1]

ctx = build_context(row)
html = render_dashboard(ctx)

st.html(html, unsafe_allow_javascript=False)