import streamlit as st
import pandas as pd

from database import (
    get_products,
    get_sales,
    get_total_sales
)

from forecast import forecast_demand, recommend_purchase
from utils import to_excel

st.title("Отчёты")
st.caption("Формирование и выгрузка отчётной документации")

report_type = st.selectbox(
    "Выберите тип отчёта",
    [
        "Каталог товаров",
        "История продаж",
        "План закупок"
    ]
)

if report_type == "Каталог товаров":

    df = pd.DataFrame(
        get_products(),
        columns=[
            "ID",
            "Название",
            "Количество",
            "Закупочная цена",
            "Минимальный остаток"
        ]
    )

    df = df.drop(columns=["ID"])
    file_name = "products"

elif report_type == "История продаж":

    df = pd.DataFrame(
        get_sales(),
        columns=[
            "ID",
            "Товар",
            "Количество",
            "Дата продажи"
        ]
    )

    df = df.drop(columns=["ID"])
    file_name = "sales"

else:

    forecast_days = st.slider(
        "Горизонт прогнозирования (дней)",
        min_value=1,
        max_value=90,
        value=14
    )

    recommendations = []

    for product in get_products():

        product_id, name, stock, price, reserve = product

        total_sales = get_total_sales(product_id)

        predicted = forecast_demand(
            total_sales,
            history_days=30,
            forecast_days=forecast_days
        )

        purchase = recommend_purchase(
            predicted,
            stock,
            reserve
        )

        recommendations.append({
            "Товар": name,
            "Остаток": stock,
            "Продано за 30 дней": total_sales,
            "Прогноз спроса": predicted,
            "Страховой запас": reserve,
            "К закупке": purchase,
            "Стоимость закупки": round(purchase * price, 2)
        })

    df = pd.DataFrame(recommendations)
    file_name = "purchase_plan"

st.subheader(report_type)

if not df.empty:

    df.insert(0, "№", range(1, len(df) + 1))

    st.dataframe(
        df,
        hide_index=True,
        width="stretch"
    )

    st.caption(f"Количество записей: {len(df)}")

    st.divider()
    st.subheader("Скачать отчёт")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="Скачать CSV",
            data=df.to_csv(
                index=False,
                sep=";"
            ).encode("utf-8-sig"),
            file_name=f"{file_name}.csv",
            mime="text/csv",
            width="stretch"
        )

    with col2:

        st.download_button(
            label="Скачать Excel",
            data=to_excel(df, report_type),
            file_name=f"{file_name}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch"
        )

else:
    st.info("Нет данных для формирования отчёта")