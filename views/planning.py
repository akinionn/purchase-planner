import streamlit as st
import pandas as pd

from database import get_products, get_total_sales
from forecast import forecast_demand, recommend_purchase

st.title("Прогнозирование закупок")

st.divider()
st.header("Прогнозирование закупок")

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

forecast_df = pd.DataFrame(recommendations)

st.dataframe(forecast_df, hide_index=True)

if not forecast_df.empty:
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Товаров к закупке",
        int((forecast_df["К закупке"] > 0).sum())
    )

    col2.metric(
        "Единиц к закупке",
        int(forecast_df["К закупке"].sum())
    )

    col3.metric(
        "Бюджет закупок",
        f'{forecast_df["Стоимость закупки"].sum():,.2f} ₽'
    )

    st.download_button(
        label="Скачать план закупок",
        data=forecast_df.to_csv(
            index=False,
            sep=";"
        ).encode("utf-8-sig"),
        file_name="purchase_plan.csv",
        mime="text/csv"
    )

if not forecast_df.empty:
    st.subheader("Рекомендуемые закупки")

    purchase_df = forecast_df[
        forecast_df["К закупке"] > 0
    ]

    if not purchase_df.empty:
        st.bar_chart(
            purchase_df,
            x="Товар",
            y="К закупке"
        )
    else:
        st.success("Закупки не требуются")