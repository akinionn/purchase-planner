import streamlit as st
import pandas as pd

from database import (
    add_product,
    get_products,
    update_product,
    delete_product
)

st.title("Управление товарами")
st.caption("Управление ассортиментом и складскими остатками")


with st.expander("Добавление товара"):

    with st.form("add_product_form", clear_on_submit=True):

        name = st.text_input("Название товара")

        quantity = st.number_input(
            "Количество",
            min_value=0,
            step=1
        )

        price = st.number_input(
            "Закупочная цена, ₽",
            min_value=0.0,
            step=100.0
        )

        min_quantity = st.number_input(
            "Минимальный остаток",
            min_value=0,
            value=5,
            step=1
        )

        submitted = st.form_submit_button("Добавить товар")

        if submitted:
            if not name.strip():
                st.error("Введите название товара")
            else:
                add_product(
                    name.strip(),
                    quantity,
                    price,
                    min_quantity
                )

                st.success("Товар успешно добавлен")

products = get_products()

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


st.header("Каталог товаров")

if not df.empty:

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Товарных позиций",
        len(df)
    )

    col2.metric(
        "Единиц на складе",
        int(df["Количество"].sum())
    )

    col3.metric(
        "Товаров ниже минимума",
        int(
            (df["Количество"] < df["Минимальный остаток"]).sum()
        )
    )

    with st.form("edit_products_form"):

        df.insert(0, "№", range(1, len(df) + 1))
        edited_df = st.data_editor(
            df,
            hide_index=True,
            disabled=["ID", "№"],
            num_rows="fixed",
            width="stretch",
            key="products_editor",
            column_config={
                "ID": None,
                "Название": st.column_config.TextColumn(
                    required=True
                ),
                "Цена": st.column_config.NumberColumn(
                    "Закупочная цена",
                    format="%.2f ₽",
                    min_value=0,
                    required=True
                ),
                "Количество": st.column_config.NumberColumn(
                    min_value=0,
                    step=1,
                    required=True
                ),
                "Минимальный остаток": st.column_config.NumberColumn(
                    min_value=0,
                    step=1,
                    required=True
                )
            }
        )

        save = st.form_submit_button("Сохранить изменения")

        if save:

            if edited_df.isna().any().any():
                st.error("Заполните все поля")

            elif edited_df["Название"].str.strip().eq("").any():
                st.error("Название не может быть пустым")

            else:
                for _, row in edited_df.iterrows():

                    update_product(
                        int(row["ID"]),
                        row["Название"].strip(),
                        int(row["Количество"]),
                        float(row["Цена"]),
                        int(row["Минимальный остаток"])
                    )

                st.session_state["products_saved"] = True
                st.rerun()

    if st.session_state.pop("products_saved", False):
        st.success("Изменения сохранены")


    st.divider()

    with st.expander("Удаление товара"):

        product_names = {
            product[0]: product[1]
            for product in products
        }

        product_id = st.selectbox(
            "Выберите товар",
            options=list(product_names.keys()),
            format_func=lambda x: f"{product_names[x]}"
        )

        st.warning(
            "При удалении товара также удаляется история его продаж."
        )

        confirm = st.checkbox("Подтверждаю удаление")

        if st.button("Удалить товар", disabled=not confirm):

            delete_product(product_id)
            st.rerun()

else:
    st.info("Каталог пуст. Добавьте первый товар.")