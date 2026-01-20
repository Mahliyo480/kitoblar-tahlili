import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re

# 1. Sahifa sozlamalari
st.set_page_config(page_title="Kitoblar Tahlili", page_icon="📚", layout="wide")
st.title("📚 Goodreads Kitoblar Analizi (101-200)")

# Ma'lumotlarni saqlash uchun ro'yxat
all_data = []

url = "https://www.goodreads.com/list/show/1.Best_Books_Ever?page=2"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Referer": "https://www.goodreads.com/"
}

# 2. Saytdan asosiy ro'yxatni yuklash
with st.spinner('Asosiy ro\'yxat yuklanmoqda...'):
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "lxml")
    kitoblar = soup.find_all('tr', itemtype="http://schema.org/Book")

st.success(f"Topilgan kitoblar soni: {len(kitoblar)}. Ma'lumotlar yig'ilmoqda...")

# 3. Faqat BITTA tsikl ishlatamiz (sinash uchun [:10] qilsangiz ham bo'ladi)
for i, qator in enumerate(kitoblar): # Hozircha 10 ta kitob, hammasi uchun [:10] ni o'chiring
    # Asosiy ma'lumotlar
    nomi_el = qator.find("a", class_="bookTitle")
    kitob_nomi = nomi_el.text.strip() if nomi_el else "Noma'lum"
    
    muallif_el = qator.find("a", class_="authorName")
    muallif_nomi = muallif_el.text.strip() if muallif_el else "Noma'lum"

    score_el = qator.find("a", string=lambda t: t and "score:" in t)
    score_val = score_el.text.strip() if score_el else "Score: 0"
    
    people_voted_el = qator.find("a", string=lambda t: t and "people voted" in t)
    voted_val = people_voted_el.text.strip() if people_voted_el else "0 voted"
    
    link_path = nomi_el.get('href') if nomi_el else ""
    toliq_link = "https://www.goodreads.com" + link_path

    # 4. Ichki sahifadan Janr va Sana
    try:
        book_res = requests.get(toliq_link, headers=headers, timeout=10)
        book_soup = BeautifulSoup(book_res.text, "lxml")
        
        # Janrlar
        janrlar_el = book_soup.find_all("span", class_="BookPageMetadataSection__genreButton")
        janr_list = [j.text for j in janrlar_el[:3]]
        janrlar_str = ", ".join(janr_list) if janr_list else "Topilmadi"

        # Sana va Yil
        sana_el = book_soup.find("p", {"data-testid": "publicationInfo"})
        if sana_el:
            toliq_sana = sana_el.text.replace("First published", "").strip()
            yil_match = re.search(r'\d{4}', toliq_sana)
            yil = yil_match.group() if yil_match else "Noma'lum"
        else:
            toliq_sana, yil = "Sana noma'lum", "Noma'lum"
    except:
        janrlar_str, toliq_sana, yil = "Yuklanmadi", "Noma'lum", "Noma'lum"

    # Ma'lumotni ro'yxatga qo'shish
    all_data.append({
        "Nomi": kitob_nomi,
        "Muallif": muallif_nomi,
        "Score": score_val,
        "Ovozlar": voted_val,
        "Janrlar": janrlar_str,
        "Sana": toliq_sana,
        "Yil": yil,
        "Havola": toliq_link
    })

    # Streamlit interfeysi
    with st.container():
        c1, c2 = st.columns([3, 1])
        with c1:
            st.markdown(f"### {i+1}. {kitob_nomi}")
            st.write(f"✍️ **Muallif:** {muallif_nomi} | 🎭 **Janr:** {janrlar_str}")
            st.write(f"📅 **Nashr:** {toliq_sana} | 🔗 [Kitob sahifasi]({toliq_link})")
        with c2:
            st.info(f"📊 {score_val}\n\n👥 {voted_val}")
        st.divider()

    time.sleep(1) # Bloklanmaslik uchun

# 5. JADVAL VA YUKLAB OLISH
if all_data:
    st.subheader("📊 Yig'ilgan ma'lumotlar jadvali")
    df = pd.DataFrame(all_data)
    st.dataframe(df, use_container_width=True)
    
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 CSV shaklida yuklab olish",
        data=csv,
        file_name='goodreads_data.csv',
        mime='text/csv',
    ) 