import streamlit as st
import pandas as pd

from datetime import date
from database import get_products, add_sale, get_sales

st.title("Управление продажами")

products = get_products()

st.divider()
st.header("Регистрация продажи")

if products:
    product_names = {
        product[0]: product[1]
        for product in products
    }

    with st.form("sale_form"):
        sale_product_id = st.selectbox(
            "Товар",
            options=list(product_names.keys()),
            format_func=lambda x: product_names[x]
        )

        sale_quantity = st.number_input(
            "Количество проданных единиц",
            min_value=1,
            step=1
        )

        sale_date = st.date_input(
            "Дата продажи",
            max_value=date.today()
        )

        if st.form_submit_button("Зарегистрировать продажу"):
            try:
                add_sale(
                    sale_product_id,
                    sale_quantity,
                    sale_date
                )
                st.rerun()

            except ValueError as e:
                st.error(str(e))
else:
    st.info("Сначала добавьте товары")

st.header("История продаж")

sales_df = pd.DataFrame(
    get_sales(),
    columns=[
        "ID",
        "Товар",
        "Количество",
        "Дата продажи"
    ]
)

sales_df.insert(0, "№", range(1, len(sales_df) + 1))

st.dataframe(
    sales_df,
    hide_index=True,
    width="stretch",
    column_config={
        "ID": None
    }
)

if not sales_df.empty:
    st.subheader("Продажи по товарам")

    sales_by_product = (
        sales_df.groupby("Товар")["Количество"]
        .sum()
        .reset_index()
    )

    st.bar_chart(
        sales_by_product,
        x="Товар",
        y="Количество"
    )
