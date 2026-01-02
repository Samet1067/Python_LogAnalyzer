import streamlit as st
from visualization.test import Visualizer

st.title("Welcome :relaxed:, LogAnalyzer at your service!!")
file = st.file_uploader(label="please upload a log file to analyze", type="log")
if file is not None:
    data = {
        "ip": ["192.168.0.1", "192.168.0.2", "192.168.0.1"],
    }
    st.write(Visualizer(data).get_test())
