# GuestPulse — O'zbek tilidagi sharhlar tahlili (ML & Biznes Dashboard)

**GuestPulse** — do'kon va restoranlar uchun o'zbek tilidagi mijozlar sharhlarini mashinaviy o'qitish (Machine Learning / NLP) yordamida tahlil qiluvchi hamda biznes qarorlari qabul qilish uchun qulay analitik dashboard taqdim etuvchi tizim.

## Asosiy imkoniyatlar
- **O'zbekcha matnni qayta ishlash (NLP):** O'zbek tilidagi apostrof variantlari (`o'`, `o‘`, `g'`, `g‘`), inkor qo'shimchalari va so'zlarni (`emas`, `yo'q`) hisobga oluvchi maxsus preprotsessing.
- **3 sinfli Sentiment Klassifikatsiya:** Sharhlarni `Ijobiy`, `Neytral` va `Salbiy` toifalarga ajratish (TF-IDF word + char_wb n-grams + ML modellari taqqoslash).
- **Biznes Dashboard:** Do'kon va restoranlar kesimida statistika, vaqt bo'yicha dinamika, asosiy muammo/maqtov mavzulari, real vaqtda sharh tekshirish va CSV fayl orqali ommaviy tahlil.
