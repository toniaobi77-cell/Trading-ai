from .helpers import image_to_base64
import streamlit as st


def apply_theme():

    bg = image_to_base64(
        "assets/backgrounds/dragon_background.png"
    )

    background = ""

    if bg:
        background = f"""
        background-image:url("data:image/png;base64,{bg}");
        background-size:cover;
        background-position:center;
        background-repeat:no-repeat;
        background-attachment:fixed;
        """

    st.markdown(
        f"""
<style>

.stApp{{
{background}
}}

[data-testid="stHeader"]{{
background:transparent;
}}

[data-testid="stSidebar"]{{
background:rgba(8,12,25,.80);
backdrop-filter:blur(20px);
}}

.block-container{{
padding-top:2rem;
}}

.glass{{
background:rgba(15,20,35,.45);
backdrop-filter:blur(20px);
border-radius:20px;
padding:25px;
border:1px solid rgba(255,255,255,.10);
box-shadow:0 0 30px rgba(0,140,255,.25);
margin-bottom:20px;
}}

.title{{
font-size:45px;
font-weight:800;
color:white;
}}

.subtitle{{
font-size:18px;
color:#dddddd;
}}

</style>
""",
        unsafe_allow_html=True,
    )
