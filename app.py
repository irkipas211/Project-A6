import streamlit as st

rose_page = st.Page("appA6.py", title="Rose Diagram", icon="🧭")
rock_page = st.Page("rock_percentage.py", title="Persentase Batuan", icon="🪨")

pg = st.navigation([rose_page, rock_page])
pg.run()
