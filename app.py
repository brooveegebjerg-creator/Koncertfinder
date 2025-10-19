import streamlit as st
import pandas as pd
import google.generativeai as genai
import smtplib
from email.mime.text import MIMEText

# 🔑 Din Gemini API-nøgle
genai.configure(api_key="AIzaSyDi2DKaSdRiNa2GNVgug-gt5s5as-IMrIg")

# ✉️ Din afsendermail (Gmail + app password)
SENDER_EMAIL = "DIN_MAIL@gmail.com"
SENDER_PASSWORD = "DIT_APP_PASSWORD"  # Brug app-password, ikke dit normale login

# Læs venues fra CSV
df = pd.read_csv("venues.csv")

st.title("🎸 Koncert Finder – AI beskeder i Kroghs stil")

tag = st.text_input("Søg efter tag (fx 'live music'):")

if tag:
    filtered = df[df["Type"].str.contains(tag, case=False, na=False)]
else:
    filtered = df

st.write(f"Viser {len(filtered)} steder")
st.dataframe(filtered)

selected = st.multiselect("Vælg steder", filtered["Navn"])

# Gem beskeder i session state så de kan sendes
if "messages" not in st.session_state:
    st.session_state.messages = {}

if st.button("🧠 Generér beskeder i Kroghs stil"):
    model = genai.GenerativeModel("gemini-2.5-flash")

    krogh_info = (
        "Krogh er et dansk rock/pop-band, der skaber en energisk og fællesskabsorienteret stemning. "
        "De appellerer både til unge og ældre, og deres koncerter handler om at samle mennesker og skabe gode oplevelser. "
        "Kroghs lyd er melodisk, levende og fuld af nærvær, med fokus på energi og publikumskontakt."
    )

    for name in selected:
        website = (
            df.loc[df["Navn"] == name, "Website"].values[0]
            if "Website" in df.columns
            else "ukendt"
        )

        prompt = (
            f"Skriv en meget kort, personlig og varm besked til stedet '{name}', hvor bandet Krogh henvender sig "
            f"for at tilbyde at spille en koncert. Brug Kroghs identitet: {krogh_info}. "
            f"Beskriv hvorfor deres musik og energi passer godt til stedet. "
            f"Brug en naturlig, menneskelig tone og nævn eventuelt noget fra websitet '{website}' "
            f"hvis det giver mening, men hold det kort og ægte. Brug ikke –, altså den der streg, og sørg for at holde teksten præcis og konkret."
        )

        with st.spinner(f"Skriver besked til {name}..."):
            response = model.generate_content(prompt)
            message = response.text.strip()
            st.session_state.messages[name] = message
            st.text_area(f"✉️ Besked til {name}", message, height=200)

# 🔽 Sektion til at sende beskeder som mail
if st.session_state.messages:
    st.header("📩 Send beskeder som mails")
    for name, message in st.session_state.messages.items():
        st.subheader(name)
        recipient = st.text_input(f"Modtager-email for {name}:", "", key=f"email_{name}")
        if st.button(f"Send besked til {name}"):
            if not recipient:
                st.warning("Du skal skrive en mailadresse først.")
            else:
                try:
                    msg = MIMEText(message)
                    msg["Subject"] = "Forespørgsel om koncert – Bandet Krogh"
                    msg["From"] = SENDER_EMAIL
                    msg["To"] = recipient

                    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                        server.login(SENDER_EMAIL, SENDER_PASSWORD)
                        server.send_message(msg)

                    st.success(f"Mail sendt til {recipient} ✅")
                except Exception as e:
                    st.error(f"Fejl: {e}")
