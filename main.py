import requests
from bs4 import BeautifulSoup
import mysql.connector

conn = mysql.connector.connect(
    user="root",
    host="localhost",
    password="mysql123",
    database="catalca_ev_ilanlari"
)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS ilanlar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ozellik VARCHAR(50),
    odasayisi VARCHAR(50),
    mahalle VARCHAR(50),
    baslik VARCHAR(255),
    fiyat INT
)
""")

base_url = "https://www.emlakjet.com/satilik-konut/istanbul-catalca?sayfa="
headers = {"User-Agent": "Mozilla/5.0"}

response = requests.get(base_url + "1", headers=headers)
soup = BeautifulSoup(response.text, "html.parser")

ilan_sayisi = int(soup.find("strong", class_="styles_strong__cw1jn").text)
sayfa_sayisi = (ilan_sayisi // 30) + 1

for i in range(1, sayfa_sayisi + 1):
    url = base_url + str(i)
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    ilanlar = soup.find_all("div", attrs={"data-type": "ilan"})

    for ilan in ilanlar:

        baslik = ilan.find("h3", class_="styles_title__aKEGQ").text.strip()

        fiyat_text = ilan.find("span", class_="styles_price__F3pMQ").text
        fiyat = int(fiyat_text.split(" ")[0].replace(".", ""))

        konum = ilan.find("span", class_="styles_location__OwJiQ").text
        mahalle = konum.split("-")[1].strip() if "-" in konum else konum.strip()

        info_div = ilan.find("div", class_="styles_quickinfoWrapper__Vsnk5")
        info_list = [i.strip() for i in info_div.text.split("|")] if info_div else []

        ozellik   = info_list[0] if len(info_list) > 0 else None
        oda_sayisi = info_list[1] if len(info_list) > 1 else None

        cursor.execute(
            """
            INSERT INTO ilanlar 
            (ozellik, odasayisi, mahalle, baslik, fiyat)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (ozellik, oda_sayisi, mahalle, baslik, fiyat)
        )
    print(f"{i}. Sayfadaki veriler kaydedildi.")
    print("Database kaydı tamamlandı.")
    conn.commit()

conn.close()

