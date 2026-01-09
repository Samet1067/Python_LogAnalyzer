import streamlit as st
from visualization.test import Visualizer
from login_parser.LoginParser import LoginParser

st.title("Welcome ☺️, LogAnalyzer at your service!!")
file = st.file_uploader(label="please upload a log file to analyze", type="log")
if file is not None:
    test = file.read().decode("utf-8").splitlines()
    # st.write(test) funktioniert
    # DateFrame : Zeit, Name, IP, Status :success/failed
    data = {
        "Zeit": ["16:32", "10:22", "11:23"],
        "Name": ["admin", "admin", "user"],
        "IP": ["192.168.0.1", "192.168.0.2", "192.168.0.1"],
        "Status": ["failed", "failed", "failed"],
    }
    v = Visualizer(data)
    col1, col2 = st.columns([3, 1])
    col1.subheader("💥 Brute-Force attempts per Hour:")
    col2.subheader("IP-Ranking by failed Logins:")
    with col1:
        # Graphic
        st.line_chart(v.show_linechart())
    with col2:
        st.dataframe(v.show_ranking())  # , use_container_width=False
    st.text(v.show_report())
    show_options = st.toggle("Show optional filters")
    if show_options:
        start_time = st.time_input("Set a Start", value=None, step=1800)
        end_time = st.time_input("Set an End", value=None, step=1800)
        fail_threshold = st.number_input("Set lower threshold for failed logins",
                                         step=1, min_value=0, icon="🚨")
        user_threshold = st.number_input("Set lower threshold for unique users",
                                         step=1, min_value=0, icon="👥")
        rate_threshold = st.number_input("Set lower threshold for seconds between attemps",
                                         step=1.0, min_value=0.0, max_value=60.0, icon="⏱")
        if start_time and end_time is not None and start_time < end_time:
            st.write("call func")
        else:
            st.write("Please select a proper time range")
    st.write(v.show_df())
