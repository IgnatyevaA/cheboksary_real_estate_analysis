
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Рынок квартир Чебоксар",
    layout="wide"
)

@st.cache_data
def load():
    return pd.read_csv(ROOT / "data/analysis.csv")

d = load()

months = ["Январь", "Февраль", "Март", "Апрель",
          "Май", "Июнь", "Июль", "Август",
          "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]

month_names = {
    f"2025-{i+1:02d}": name
    for i, name in enumerate(months)
}

def fmt(value):
    return f"{value:,.0f}".replace(",", " ")

st.title("Цены на квартиры в Чебоксарах - анализ рынка и аномалий")
st.caption("2025 год. Цены предложений, а не сделок. Декабрь неполный.")

st.sidebar.header("Фильтры")

month = st.sidebar.selectbox(
    "Месяц", ["Все"] + sorted(d.month.unique()),
    format_func=lambda x: month_names.get(x, x)
)

rooms = sorted(
    d.room_group.unique(),
    key=lambda x: int(x) if str(x).isdigit() else 999
)

room = st.sidebar.selectbox("Количество комнат", ["Все"] + rooms)

mode = st.sidebar.selectbox(
    "Аномалии", ["Все", "Только аномалии", "Без аномалий"]
)

f = d.copy()

if month != "Все":
    f = f[f.month == month]

if room != "Все":
    f = f[f.room_group == room]

if mode != "Все":
    f = f[f.any_outlier.eq(mode == "Только аномалии")]

if f.empty:
    st.warning("Нет записей для выбранных фильтров")
    st.stop()

a, b, c, e = st.columns(4)

a.metric("Количество записей", fmt(len(f)))
b.metric("Медианная цена", fmt(f.price.median()) + " ₽")
c.metric("Медиана за м²", fmt(f.price_per_m2.median()) + " ₽")
e.metric("Доля аномалий", f"{f.any_outlier.mean()*100:.1f}%".replace(".", ","))

st.subheader("Динамика медианной цены за м²")

trend = f.groupby("month").price_per_m2.median()
trend.index = [
    f"{int(m[-2:]):02d}. {month_names[m]}"
    for m in trend.index
]
st.line_chart(trend)
st.caption("Декабрь представлен данными по 11 декабря.")
st.subheader("Стоимость квадратного метра по количеству комнат")

room_prices = f.groupby("room_group").price_per_m2.median()
room_prices = room_prices.reindex(
    [r for r in rooms if r in room_prices.index]
)
st.bar_chart(room_prices, sort=False)

st.subheader("Сравнение географических зон")

valid = (
    f.coords_lat.between(55.9, 56.3)
    & f.coords_lng.between(47, 47.5)
)

geo = f.loc[valid].copy()

geo["Зона"] = geo.coords_lng.map(
    lambda x: "Западная" if x < 47.22
    else "Центральная" if x < 47.30
    else "Восточная"
)

if not geo.empty:
    st.bar_chart(geo.groupby("Зона").price_per_m2.median())

st.caption("Зоны выделены по долготе и не являются административными районами.")

st.subheader("География объявлений")

if not geo.empty:
    points = geo.rename(
        columns={"coords_lat": "lat", "coords_lng": "lon"}
    )
    st.map(points[["lat", "lon"]], size=20, color="#4682B4")

st.subheader("Объявления и аномалии")

table = f[[
    "date", "price", "area", "price_per_m2",
    "room_group", "floor_group", "any_outlier"
]].copy()

table.columns = [
    "Дата", "Цена, ₽", "Площадь, м²", "Цена за м², ₽",
    "Комнаты", "Этаж", "Аномалия"
]

table["Цена за м², ₽"] = table["Цена за м², ₽"].round().astype(int)
table["Аномалия"] = table["Аномалия"].map({True: "Да", False: "Нет"})

st.dataframe(table, width="stretch", hide_index=True)

st.download_button(
    "Скачать выборку CSV",
    table.to_csv(index=False, sep=";").encode("utf-8-sig"),
    "selection.csv",
    "text/csv"
)

st.caption(
    "Аномалии определены методом IQR по полной выборке. "
    "Наличие аномалии не обязательно означает ошибку в объявлении."
)
