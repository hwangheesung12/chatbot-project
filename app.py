import streamlit as st

# st.title("강남구청")dsa

# st.write("Hello World")

page_1 = st.Page("page.py")
page_2 = st.Page("page2.py")
# page_3 = st.Page("page_3.py")

pages = st.navigation([page_1, page_2], position="top")

pages.run()