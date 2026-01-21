import streamlit as st
from visualization.Visualizer import Visualizer
from login_parser.LoginParser import LoginParser
import pandas as pd
from analyzer.Regel_basierte_Auswertung import RuleBased
from analyzer.Ml_auswertung import MLBased
from analyzer.Feature_Extraction import FeatureExtraction
from analyzer.Evaluate import Evaluate
from datetime import datetime, time

FAILED_TRESHOLD = 5
USER_THRESHOLD = 3
RATE_THRESHOLD = 6.0
MAX_WEIGHT = 2.0
RULE_WEIGHT = 1.0


@st.cache_data
def parse_log_file(file):
    """
    Liest eine SSH Logdatei ein, parst Login-Ereignisse und
    fügt das jahr hinzu und gibt sie als DataFrame zurück.

    Args:
        file :
            Dateiobjekt (z. B. hier aus einem Upload),
            das die Logdaten enthält.

    Returns:
        pd.DataFrame
            DataFrame mit den geparsten Login-Ereignissen, inklusive
            normalisiertem Zeitstempel.
    """
    input_lines = file.read().decode("utf-8").splitlines()
    p = LoginParser()
    data = p.parse_file(input_lines)
    df = pd.DataFrame(data)
    return df


@st.cache_data
def pipeline(data: pd.DataFrame, fail_threshold: int, user_threshold: int, rate_threshold: float,
             start: datetime, end: datetime, max_weight: float, rule_weight: float) -> pd.DataFrame | None:
    """
    Führt die komplette Analyse-Pipeline zur erkennung
    verdächtiger Login-Aktivitäten aus.
    Die Ergebnisse werden zwischengespeichert (Streamlit Cache),
    um wiederholte Berechnungen mit identischen Parametern zu vermeiden.
    source: https://docs.streamlit.io/develop/concepts/architecture/caching

    Args:
        data : pd.DataFrame
            DataFrame mit geparsten Login-Ereignissen.
        fail_threshold : int
            Schwellwert für die Anzahl fehlgeschlagener Login-Versuche.
        user_threshold : int
            Schwellwert für die Anzahl unterschiedlicher Benutzernamen.
        rate_threshold : float
            Schwellwert für die Login-Rate.
        start : datetime
            Startzeitpunkt des Analysezeitraums.
        end : datetime
            Endzeitpunkt des Analysezeitraums.
        max_weight : float
            Maximaler kombinierter Score.
        rule_weight : float
            Gewichtung des regelbasierten Anteils im Gesamtscore.

    Returns:
        pd.DataFrame | None
            DataFrame mit kombinierten Bedrohungswerten pro IP-Adresse
            oder None
    """
    feature = FeatureExtraction()
    data = feature.cut(data, start, end)

    if data.empty:
        return None

    features = feature.extract_features(data)

    rule = RuleBased(
        threshold_failed=fail_threshold,
        threshold_users=user_threshold,
        threshold_rate=rate_threshold
    )
    data = rule.detect(data, features)

    model = MLBased(max_samples="auto")
    model.fit(features)
    ml_result = model.predict(data, features)

    evaluated = Evaluate(max_weight=max_weight, rule_weight=rule_weight)
    result = evaluated.combine_scores(ml_result)

    return result


def initialize_session_state(file):
    """ Löscht cache wenn file gewechselt wird """
    if (
        'uploaded_file_name' not in st.session_state
        or st.session_state.uploaded_file_name != file.name
    ):
        st.session_state.uploaded_file_name = file.name
        if 'result' in st.session_state:
            del st.session_state.result


def main():
    """
    Startpunkt der Streamlit-Anwendung zur Analyse von Login-Logdateien.

    Die Funktion steuert den kompletten Ablauf der Benutzerinteraktion:
    - einlesen und parsen der Datei
    - ausführung der Pipeline
    - visualisierung der Daten

    sources:  https://docs.streamlit.io/develop/api-reference/widgets/st.toggle
              https://docs.streamlit.io/develop/api-reference/widgets/st.number_input
              https://docs.streamlit.io/develop/api-reference/layout/st.columns
              https://docs.streamlit.io/develop/api-reference/charts/st.line_chart
              https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
              https://docs.streamlit.io/develop/api-reference/widgets/st.date_input
              https://streamlit-emoji-shortcodes-streamlit-app-gwckff.streamlit.app

    """
    st.title("Welcome ☺️, LogAnalyzer at your service!!")

    file = st.file_uploader(label="please upload a log file to analyze", type="log")

    if file is None:
        return

    initialize_session_state(file)

    data = parse_log_file(file)
    start_time = data['timestamp'].min()
    end_time = data['timestamp'].max()

    if 'result' not in st.session_state:
        st.session_state.result = pipeline(data, FAILED_TRESHOLD, USER_THRESHOLD, RATE_THRESHOLD,
                                           start_time, end_time, MAX_WEIGHT, RULE_WEIGHT)

    result = st.session_state.result

    if result is None or result.empty:
        st.warning("No log entries found in this time-range, analyzing with default Time-range")
        result = pipeline(data, FAILED_TRESHOLD, USER_THRESHOLD,
                          RATE_THRESHOLD, start_time, end_time,
                          MAX_WEIGHT, RULE_WEIGHT)

    v = Visualizer(result)
    col1, col2 = st.columns([3, 1])
    col1.subheader("💥 Failed attempts:")
    col2.subheader("IP-Ranking by failed Logins:")
    with col1:
        # Graphic
        st.line_chart(v.show_linechart())
    with col2:
        st.dataframe(v.show_ranking())  # , use_container_width=False
    show_options = st.toggle("Show optional filters")
    only_unique_ip = st.toggle("Show only unique IPs")
    if show_options:
        start_date = st.date_input("Set a Start", min_value=start_time.date(), max_value=end_time.date(),
                                   value=start_time.date())
        end_date = st.date_input("Set an End", min_value=start_time.date(), max_value=end_time.date(),
                                 value=end_time.date())

        start_datetime = datetime.combine(start_date,
                                          time(0, 0, 0))  # combine years/days/months with hours,minutes,seconds
        end_datetime = datetime.combine(end_date, time(23, 59, 59))

        fail_threshold = st.number_input("Set lower threshold for failed logins",
                                         step=1, min_value=0, value=5, icon="🚨")
        user_threshold = st.number_input("Set lower threshold for unique users",
                                         step=1, min_value=0, value=3, icon="👥")
        rate_threshold = st.number_input("Set lower threshold for seconds between attemps",
                                         step=1.0, min_value=0.0, max_value=500.0, value=6.0, icon="⏱")
        max_weight = st.number_input("Set maximum weight for rule based and Ml scoring",
                                     step=1.0, min_value=1.0, max_value=100.0, value=2.0)
        rule_weight = st.number_input("Set weight for rule based and Ml scoring",
                                      step=0.1, min_value=0.0, max_value=max_weight, value=1.0)

        if st.button("Rerun Analysis"):
            st.session_state.result = pipeline(data, fail_threshold, user_threshold, rate_threshold, start_datetime,
                                               end_datetime,
                                               max_weight, rule_weight)
            st.rerun()
    st.write(v.show_df(unique_ip=only_unique_ip))


main()
