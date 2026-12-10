"""Generate a realistic Uzbek-language customer reviews dataset for shops and restaurants."""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

SEED = 42

BUSINESSES = {
    "Restoran": [
        ("Rayhon Milliy Taomlar", "Milliy taomlar"),
        ("Beshqozon Osh Markazi", "Milliy taomlar"),
        ("Oqtepa Lavash", "Fast Food"),
        ("Evos", "Fast Food"),
        ("Safia Qandolatchilik", "Kafe & Qandolat"),
        ("Bon! Kafe", "Kafe & Qandolat"),
        ("Chorsu Choyxonasi", "Milliy taomlar"),
        ("Tandir House", "Milliy taomlar"),
    ],
    "Do'kon": [
        ("Korzinka", "Supermarket"),
        ("Makro", "Supermarket"),
        ("Havas", "Supermarket"),
        ("Texnomart", "Elektronika"),
        ("Mediapark", "Elektronika"),
        ("Terra Pro", "Kiyim-kechak"),
        ("Respect Kiyim Do'koni", "Kiyim-kechak"),
        ("Baraka Market", "Supermarket"),
    ],
}

RESTAURANT_POSITIVE = [
    "Ovqatlari juda mazali, ayniqsa oshi va shashligi og'izda eriydi, albatta yana kelamiz.",
    "Ofitsiantlar juda xushmuomala va chaqqon, buyurtmamiz 10 daqiqada tayyor bo'ldi.",
    "Interyer toza va shinam, oilaviy tushlik qilish uchun ajoyib joy ekan.",
    "Porsiyalar katta va narxlari hamyonbop, sifatiga gap yo'q.",
    "Nonushta va kofe juda zo'r, xodimlar doimo tabassum bilan kutib olishadi.",
    "Yetkazib berish juda tez ishladi, taomlar issiq holatda yetib keldi.",
    "Kaboblari yumshoq va sersuv, salatlar ham yangi mahsulotlardan tayyorlangan.",
    "Bolalar uchun ham alohida burchak bor ekan, oilamizga juda yoqdi.",
    "Manti va somsalari xuddi uy taomidek mazali, oshpazlarga rahmat!",
    "Dessertlari yangi va juda shirin, choy ham ajoyib damlangan.",
    "Xizmat ko'rsatish darajasi yuqori, stollar har doim toza va ozoda.",
    "Lavashi juda mazali va to'yimli, sousi ham me'yorida solingan.",
    "Bayram kunlari ham tartib-intizom zo'r, kutish vaqti deyarli bo'lmadi.",
    "Tovuq qanotchalari qarsildoq va mazali, do'stlar bilan borishga zo'r joy.",
    "Ichimliklar salqin, taomlar esa issiq va xushbo'y, hammasi a'lo darajada.",
]

RESTAURANT_NEUTRAL = [
    "Ovqatlari yomon emas, lekin narxlari biroz balandroq tuyuldi.",
    "Taomlar mazali, biroq dam olish kunlari joy topish qiyinroq ekan.",
    "O'rtacha restoran, menyuda tanlov ko'p, lekin alohida ajralib turadigan jihati yo'q.",
    "Ofitsiantlar yaxshi ishladi, faqat buyurtma biroz kechikib keldi.",
    "Kofesi oddiy, shirinliklari esa yaxshi, narxi o'rtacha.",
    "Joyi shinam, lekin musiqa biroz baland qo'yilgan ekan.",
    "Lavashning ta'mi yaxshi, ammo kartoshka fri biroz sovuqroq keldi.",
    "Xizmat ko'rsatish normal, lekin avtoturargoh kichkina ekan.",
    "Somsasi mazali, lekin choyni ancha kutib qoldik.",
    "Umuman olganda yomon emas, shunchaki oddiy kundalik ovqatlanish uchun bo'ladi.",
    "Porsiya hajmi o'rtacha, qorin to'yadi, lekin yana qo'shimcha zakaz berishga to'g'ri keldi.",
    "Tozaligi yaxshi, ammo xodimlar soni kamroq ko'rindi.",
]

RESTAURANT_NEGATIVE = [
    "Ofitsiantni 20 daqiqa kutdik, umuman e'tibor berishmadi, xizmat juda yomon.",
    "Ovqat sovuq va sho'r bo'lib keldi, narxiga umuman arzimaydi.",
    "Stollar kir, idish-tovoqlar yaxshi yuvilmagan ekan, ishtahamiz bo'g'ildi.",
    "Yetkazib berish 1.5 soatga kechikdi, buyurtma ham noto'g'ri keldi.",
    "Narxlari osmon, porsiyasi esa juda kichkina, boshqa kelmaymiz.",
    "Go'sht yaxshi pishmagan va hidi bor edi, juda hafsalamiz pir bo'ldi.",
    "Administrator qo'pol muomala qildi, mijozlarga hurmat yo'q ekan.",
    "Kofe suvdek bemaza, desert esa kechagi qolib ketgan narsaga o'xshaydi.",
    "Hisobda ortiqcha narsa qo'shib yozishibdi, tekshirmasak aldab ketisharkan.",
    "Fast food bo'lishiga qaramay juda sekin ishlashadi, navbat cho'zilib ketgan.",
    "Salat ichidan begona narsa chiqdi, gigiyena qoidalariga umuman rioya qilinmaydi.",
    "Konditsioner ishlamayapti, ichkarida havo dim va issiq.",
    "Oshning guruchi ezilib ketgan, yog'i ham haddan tashqari ko'p.",
    "Buyurtmani bekor qilishga majbur bo'ldik, chunki 40 daqiqada ham tayyor bo'lmadi.",
    "Xizmat sifati oxirgi paytda keskin tushib ketgan, afsus.",
]

SHOP_POSITIVE = [
    "Mahsulotlar har doim yangi va sarxil, meva-sabzavotlar sifati a'lo.",
    "Kassada navbat yo'q, sotuvchilar juda muloyim va yordamga tayyor.",
    "Chegirmalar va aksiyalar tez-tez bo'lib turadi, narxlar hamyonbop.",
    "Do'kon ichi keng, yorug' va tartibli, kerakli narsani topish juda oson.",
    "Kiyimlarning matosi sifatli va tikilishi chiroyli, o'lchamlar hammasi bor.",
    "Texnika mahsulotlariga rasmiy kafolat berishdi, maslahatchi hamma narsani tushuntirdi.",
    "Onlayn buyurtma qilgan edim, xuddi o'sha kuni eshiktagacha olib kelib berishdi.",
    "Non va pishiriqlar bo'limi juda zo'r, hamma narsa issiq va mazali.",
    "Mahsulotlar assortimenti keng, boshqa do'konlarda topilmagan narsani shu yerdan oldim.",
    "Sotuvchi qiz juda samimiy, tanlashda yaxshi maslahat berdi, rahmat!",
    "Qadoqlash juda chiroyli va mustahkam, sovg'a uchun ham zo'r tanlov.",
    "Narx yorliqlari aniq qo'yilgan, kassa chekida ham hammasi to'g'ri chiqdi.",
    "Bo'lib to'lash shartlari qulay va tez rasmiylashtirildi.",
    "Tozalik va tartib zo'r, aravachalar ham toza va soz holatda.",
    "Sut mahsulotlarining muddati hammasi yangi, doim shu do'kondan xarid qilaman.",
]

SHOP_NEUTRAL = [
    "Do'kon yaxshi, lekin kechqurun kassalarda biroz navbat bo'ladi.",
    "Assortiment yomon emas, ammo ba'zi mahsulotlarning narxi bozordan qimmatroq.",
    "Oddiy supermarket, kundalik xaridlar uchun qulay, lekin alohida yangilik yo'q.",
    "Kiyimlar chiroyli, faqat mening o'lchamim tugab qolgan ekan.",
    "Sotuvchilar normal muomala qiladi, lekin ko'pincha band bo'lishadi.",
    "Mahsulotlar joylashuvi tushunarli, lekin avtoturargohda joy kam.",
    "Chegirmalar bor, lekin faqat ma'lum kartalar orqali amal qilar ekan.",
    "Sifati o'rtacha, narxiga mos keladi.",
    "Yetkazib berish xizmati bor, lekin vaqtini aniq aytishmaydi.",
    "Ichkarida havo yaxshi, biroq kassa soni kamroq ishlayapti.",
    "Mahsulotlar bor, lekin yangi kolleksiya hali kelmagan ekan.",
    "Umuman olganda yomon emas, uyga yaqin bo'lgani uchun kirib turaman.",
]

SHOP_NEGATIVE = [
    "Muddati o'tgan sut mahsulotini sotishayotgan ekan, juda ehtiyotsizlik!",
    "Peshtaxtadagi narx bilan kassadagi narx umuman to'g'ri kelmadi, aldashyapti.",
    "Kassada faqat bitta odam ishlayapti, 25 daqiqa navbatda turdik.",
    "Sotuvchi mijoz bilan qo'pol gaplashdi, savol bersangiz javob berishni xohlamaydi.",
    "Sotib olgan texnikam 2 kunda buzilib qoldi, almashtirib berishni cho'zishyapti.",
    "Meva-sabzavotlar ezilgan va chiriy boshlagan, sifati juda past.",
    "Kiyim bir marta yuvishda rangi chiqib ketdi, sifatsiz mato ekan.",
    "Do'kon ichi tartibsiz, pollar kir va yoqimsiz hid bor.",
    "Qaytarib berish xizmati juda yomon, chek bo'lsa ham bosh og'riq qilishdi.",
    "Narxlar haddan tashqari qimmat, xuddi shu narsa qo'shni do'konda arzonroq.",
    "Onlayn buyurtmada boshqa rangdagi mahsulotni yuborishibdi, javobgarlik yo'q.",
    "Qorovul haddan tashqari shubha bilan qaraydi, o'zingizni noqulay his qilasiz.",
    "Aksiya deb yozib qo'yishgan, lekin kassada eski narxda hisoblashdi.",
    "Paketlar sifatsiz, uyga yetmasdan yirtilib ketdi.",
    "Xizmat ko'rsatish nol, boshqa bu do'konga kirmayman.",
]

# Contextual modifiers to create rich, realistic linguistic variety in Uzbek
PREFIXES_POS = ["", "Rostdan ham ", "Albatta, ", "Juda zo'r joy: ", "Mengacha yoqdi: ", "Tavsiya qilaman! "]
SUFFIXES_POS = ["", " Rahmat!", " Barakalla!", " 5 ball!", " Yana kelamiz.", " Zo'r!"]

PREFIXES_NEU = ["", "Umuman olganda, ", "Menimcha, ", "Xulosa qilib aytsam, ", "Qisqasi, "]
SUFFIXES_NEU = ["", " Bo'ladi.", " Yomon emas.", " O'rtacha.", " Shunaqa gaplar."]

PREFIXES_NEG = ["", "Afsuski, ", "Juda yomon: ", "Asabim buzildi, ", "Tavsiya qilmayman! ", "Achinarli holat: "]
SUFFIXES_NEG = ["", " Afsus!", " Juda yomon!", " Qayta kirmayman.", " E'tibor beringlar!"]

APOSTROPHE_VARIANTS = ["'", "‘", "’"]


def vary_apostrophes(text: str, rng: random.Random) -> str:
    """Randomly vary Uzbek apostrophe style to mimic real user input."""
    choice = rng.choice(APOSTROPHE_VARIANTS)
    if choice == "'":
        return text
    return text.replace("'", choice)


def build_dataset(target_per_group: int = 90) -> pd.DataFrame:
    """Build a balanced, realistic Uzbek review dataset across Restoran and Do'kon."""
    rng = random.Random(SEED)
    end_date = datetime(2026, 12, 10)
    start_date = end_date - timedelta(days=180)

    pools = {
        ("Restoran", "positive"): (RESTAURANT_POSITIVE, PREFIXES_POS, SUFFIXES_POS, [5, 5, 5, 4]),
        ("Restoran", "neutral"): (RESTAURANT_NEUTRAL, PREFIXES_NEU, SUFFIXES_NEU, [3, 3, 4, 3]),
        ("Restoran", "negative"): (RESTAURANT_NEGATIVE, PREFIXES_NEG, SUFFIXES_NEG, [1, 1, 2, 1]),
        ("Do'kon", "positive"): (SHOP_POSITIVE, PREFIXES_POS, SUFFIXES_POS, [5, 5, 4, 5]),
        ("Do'kon", "neutral"): (SHOP_NEUTRAL, PREFIXES_NEU, SUFFIXES_NEU, [3, 3, 4, 3]),
        ("Do'kon", "negative"): (SHOP_NEGATIVE, PREFIXES_NEG, SUFFIXES_NEG, [1, 1, 2, 1]),
    }

    rows = []
    seen_texts = set()
    review_id = 1

    for (category, sentiment), (templates, prefixes, suffixes, rating_choices) in pools.items():
        count = 0
        attempts = 0
        while count < target_per_group and attempts < target_per_group * 20:
            attempts += 1
            base = rng.choice(templates)
            pref = rng.choice(prefixes)
            suff = rng.choice(suffixes)

            if pref and base[0].isupper():
                text = pref + base[0].lower() + base[1:] + suff
            else:
                text = pref + base + suff

            text = vary_apostrophes(text.strip(), rng)
            norm_key = text.lower()
            if norm_key in seen_texts:
                continue
            seen_texts.add(norm_key)

            business_name, subcategory = rng.choice(BUSINESSES[category])
            days_offset = rng.randint(0, 180)
            date_str = (start_date + timedelta(days=days_offset)).strftime("%Y-%m-%d")
            rating = rng.choice(rating_choices)

            rows.append(
                {
                    "id": review_id,
                    "date": date_str,
                    "business_name": business_name,
                    "category": category,
                    "subcategory": subcategory,
                    "rating": rating,
                    "review_text": text,
                    "sentiment": sentiment,
                }
            )
            review_id += 1
            count += 1

    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    df["id"] = range(1, len(df) + 1)
    return df


def main() -> None:
    out_path = Path(__file__).resolve().parents[2] / "data" / "uzbek_reviews.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df = build_dataset(target_per_group=90)
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"Saved {len(df)} reviews to {out_path}")
    print(df.groupby(["category", "sentiment"]).size())


if __name__ == "__main__":
    main()
