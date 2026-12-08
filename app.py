import streamlit as st
import subprocess
import sys

from streamlit.runtime.scriptrunner import get_script_run_ctx
from database import (
    init_db
)

def main():
    st.set_page_config(
        page_title="Purchase Planner",
        layout="wide"
    )

    init_db()

    pages = [
        st.Page("views/dashboard.py", title="Главная"),
        st.Page("views/products.py", title="Товары"),
        st.Page("views/sales.py", title="Продажи"),
        st.Page("views/planning.py", title="Прогнозирование"),
        st.Page("views/reports.py", title="Отчёты")
    ]

    navigation = st.navigation(pages)
    navigation.run()

    

if __name__ == "__main__":
    if get_script_run_ctx(suppress_warning=True) is None:
        subprocess.run([
            sys.executable,
            "-m",
            "streamlit",
            "run",
            __file__,
            "--server.port=8509"
        ])
    else:
        main()