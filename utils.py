from io import BytesIO
import pandas as pd


def to_excel(df, sheet_name="Отчёт"):
    buffer = BytesIO()

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(
            writer,
            index=False,
            sheet_name=sheet_name
        )

    return buffer.getvalue()