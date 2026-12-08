import streamlit as st
import pandas as pd

from database import get_products, get_sales

st.title("Главная")
st.caption("Обзор состояния предприятия")

products = get_products()
sales = get_sales()

df = pd.DataFrame(
    products,
    columns=[
        "ID",
        "Название",
        "Количество",
        "Цена",
        "Минимальный остаток"
    ]
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Товарных позиций", len(df))

col2.metric(
    "Единиц на складе",
    int(df["Количество"].sum())
)

col3.metric(
    "Стоимость запасов",
    f'{(df["Количество"] * df["Цена"]).sum():,.0f} ₽'
)

col4.metric(
    "Всего продано",
    sum(sale[2] for sale in sales)
)

st.divider()

st.subheader("Остатки товаров")

if not df.empty:
    st.bar_chart(
        df,
        x="Название",
        y="Количество"
    )
else:
    st.info("Добавьте товары для отображения аналитики")