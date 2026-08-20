import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from io import BytesIO


# ======================================
# PAGE SETTINGS
# ======================================

st.set_page_config(
    page_title="NSE Intelligence Terminal",
    page_icon="📈",
    layout="wide"
)


# ======================================
# NSE SESSION
# ======================================

def nse_session():

    session = requests.Session()

    session.headers.update({

        "User-Agent":
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",

        "Accept":
        "application/json",

        "Referer":
        "https://www.nseindia.com/"
    })


    session.get(
        "https://www.nseindia.com/",
        timeout=20
    )

    return session



# ======================================
# LIVE DATA
# ======================================

def get_live_nifty():

    session = nse_session()


    url = (
        "https://www.nseindia.com/api/allIndices"
    )


    response = session.get(
        url,
        timeout=20
    )


    data = response.json()


    for item in data["data"]:

        if item["index"] == "NIFTY 50":

            return item


    return None



# ======================================
# HISTORICAL DATA
# ======================================

def get_history(
    index_name,
    start_date,
    end_date
):

    session = nse_session()


    url = (

        "https://www.nseindia.com/api/"
        "historicalOR/indicesHistory?"

        f"indexType={index_name}"

        f"&from={start_date}"

        f"&to={end_date}"

    )


    response = session.get(
        url,
        timeout=20
    )


    data = response.json()


    return data.get("data",[])




# ======================================
# CLEAN HISTORY
# ======================================

def clean_history(records):

    df = pd.DataFrame(records)


    if df.empty:

        return df


    df = df.rename(columns={

        "EOD_TIMESTAMP":"Date",

        "EOD_OPEN_INDEX_VAL":"Open",

        "EOD_HIGH_INDEX_VAL":"High",

        "EOD_LOW_INDEX_VAL":"Low",

        "EOD_CLOSE_INDEX_VAL":"Close"

    })


    df = df[[
        "Date",
        "Open",
        "High",
        "Low",
        "Close"
    ]]


    for c in [
        "Open",
        "High",
        "Low",
        "Close"
    ]:

        df[c]=pd.to_numeric(
            df[c],
            errors="coerce"
        )


    df["Date"]=pd.to_datetime(
        df["Date"],
        errors="coerce"
    )


    df=df.sort_values(
        "Date"
    )


    return df



# ======================================
# HEADER
# ======================================

st.title(
    "📈 NSE Intelligence Terminal"
)


st.caption(
    "Live Market + Historical Comparison Engine"
)


st.divider()



# ======================================
# SIDEBAR
# ======================================

st.sidebar.header(
    "Market Controls"
)


index = st.sidebar.selectbox(

    "Select Index",

    [
        "NIFTY 50",
        "NIFTY BANK"
    ]

)


today = datetime.today()


start = st.sidebar.date_input(

    "From Date",

    today.date()-timedelta(days=30)

)


end = st.sidebar.date_input(

    "To Date",

    today.date()

)


load = st.sidebar.button(

    "🚀 Load Market Data"

)



# ======================================
# LOAD DATA
# ======================================

if load:


    with st.spinner(
        "Connecting NSE..."
    ):


        live=get_live_nifty()


        history=get_history(

            index,

            start.strftime("%d-%m-%Y"),

            end.strftime("%d-%m-%Y")

        )


        hist_df=clean_history(
            history
        )


        st.session_state.live=live

        st.session_state.history=hist_df



# ======================================
# DISPLAY LIVE DATA
# ======================================

if "live" in st.session_state:


    live=st.session_state.live


    st.subheader(
        "🔥 Live Market"
    )


    c1,c2,c3,c4=st.columns(4)


    c1.metric(

        "NIFTY 50",

        live["last"]

    )


    c2.metric(

        "Change",

        live["variation"]

    )


    c3.metric(

        "Change %",

        str(live["percentChange"])+"%"

    )


    c4.metric(

        "Previous Close",

        live["previousClose"]

    )


    st.divider()



# ======================================
# HISTORICAL ANALYSIS
# ======================================


if "history" in st.session_state:


    df=st.session_state.history


    if not df.empty:


        st.subheader(
            "📊 Historical Comparison"
        )


        latest=df.iloc[-1]


        previous=df.iloc[-2]


        change=(

            latest["Close"]

            -

            previous["Close"]

        )


        percent=(

            change

            /

            previous["Close"]

        )*100



        a,b,c=st.columns(3)


        a.metric(

            "Latest Close",

            round(
                latest["Close"],
                2
            )

        )


        b.metric(

            "Previous Close",

            round(
                previous["Close"],
                2
            )

        )


        c.metric(

            "Day Movement",

            round(change,2),

            f"{percent:.2f}%"

        )


        st.divider()



        # Performance


        first=df.iloc[0]["Close"]


        last=df.iloc[-1]["Close"]


        total_return=(

            (last-first)

            /

            first

        )*100



        st.metric(

            "Period Return",

            f"{total_return:.2f}%"

        )



        # Chart


        st.subheader(
            "📈 Closing Price Trend"
        )


        fig=px.line(

            df,

            x="Date",

            y="Close",

            markers=True,

            title="NIFTY Closing Movement"

        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )



        # Table


        st.subheader(
            "📋 Historical Data"
        )


        st.dataframe(

            df,

            use_container_width=True

        )



        # Excel


        buffer=BytesIO()


        with pd.ExcelWriter(
            buffer,
            engine="openpyxl"
        ) as writer:


            df.to_excel(

                writer,

                index=False,

                sheet_name="History"

            )


        st.download_button(

            "💾 Download Excel",

            buffer.getvalue(),

            file_name="NSE_Historical_Data.xlsx"

        )



    else:


        st.warning(
            "No historical data found"
        )



else:


    st.info(
        "Select dates and click Load Market Data"
    )