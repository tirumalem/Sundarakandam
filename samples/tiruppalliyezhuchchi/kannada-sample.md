# Thiruppalliyezhuchchi (ತಿರುಪ್ಪಳ್ಳಿಯೆಳುಚ್ಚಿ): how the easy Kannada is made

Made by `python3 tools/naalayiram/sample.py tiruppalliyezhuchchi 1 2`. Every line here is produced by the rules in `tools/naalayiram/convert.py`; nothing is typed by hand.

Steps for each line:

1. Take the prapatti.com Roman (IAST) line. Its letters: z = ழ, ḻ = ள, ṟ = ற, ṭr = ற்ற.
2. Write it in the "sound form" (one letter per Tamil sound): z → ḻ, ḻ → ḷ, ṭr → ṟṟ.
3. Join a word that starts with a doubled consonant (kk, cc, tt, pp) to the word before (green).
4. Write each sound with its Kannada letter. ழ → ಯ (red), ற → ರ (blue), ன்ற → ನ್ರ, ற்ற → ಟ್ರ, ள → ಳ, a nasal before a stop of its own class and a final m → ಂ.
5. The English line comes from the same sound form (aa ee oo, th dh, zh red, r blue), so Kannada and English always match.
6. Full split (the page default, as on the Sundarakandam page): cut long words into chunks where acharya.org has a word break. No letter changes: a cut never falls inside a written letter, so the consonant before a vowel goes with that vowel (as पुन रेव, not पुनर् एव), and a doubled consonant is shared half and half (vidattinuk kanungi). Middle way: the words as prapatti.com writes them, joined as in step 3.

In the Kannada column **bold** = coloured letter (ಯ for ழ, ರ for ற) and _italic_ = joined letters (green on the page).

## Pāsuram 1 (chanted twice)

| # | prapatti.com IAST | Tamil | Kannada | English | Rules used |
|---|---|---|---|---|---|
| 1 | kadiravan kuṇadiśai ccigaram vandaṇaindān | கதிரவன் குணதிசை_ச்சி_கரம் வந்தணைந்தான் | ಕದಿರವನ್ ಕುಣದಿಶೈ_ಚ್ಚಿ_ಗರಂ ವಂದಣೈಂದಾನ್ | kadhiravan kunadhisai_cch_igaram vandhanaindhaan | join cc… to the word before; nasal before its stop, and final m → ಂ |
| 2 | kanai iruḻ aganṟadu kālaiyam pozudāy | கனை இருள் அகன்றது காலையம் பொழுதாய் | ಕನೈ ಇರುಳ್ ಅಗ**ನ್ರ**ದು ಕಾಲೈಯಂ ಪೊ**ಯು**ದಾಯ್ | kanai irul agan**r**adhu kaalaiyam po**zh**udhaay | ழ → ಯ (red); ன்ற → ನ್ರ (blue); nasal before its stop, and final m → ಂ |
| 3 | madu virindozugina māmalar ellām | மது விரிந்தொழுகின மாமலர் எல்லாம் | ಮದು ವಿರಿಂದೊ**ಯು**ಗಿನ ಮಾಮಲರ್ ಎಲ್ಲಾಂ | madhu virindho**zh**ugina maamalar ellaam | ழ → ಯ (red); nasal before its stop, and final m → ಂ |
| 4 | vānavar araśargaḻ vandu vandīṇḍi | வானவர் அரசர்கள் வந்து வந்தீண்டி | ವಾನವರ್ ಅರಶರ್ಗಳ್ ವಂದು ವಂದೀಂಡಿ | vaanavar arasargal vandhu vandheendi | nasal before its stop, and final m → ಂ |
| | *half-verse gap* | | | | |
| 5 | edirdiśai niṟaindanar ivaroḍum pugunda | எதிர்திசை நிறைந்தனர் இவரொடும் புகுந்த | ಎದಿರ್ದಿಶೈ ನಿ**ರೈಂ**ದನರ್ ಇವರೊಡುಂ ಪುಗುಂದ | edhirdhisai ni**r**aindhanar ivarodum pugundha | ற → ರ (blue); nasal before its stop, and final m → ಂ |
| 6 | iruṅgaḻiṭrīṭṭamum piḍiyoḍu muraśum | இருங்களிற்றீட்டமும் பிடியொடு முரசும் | ಇರುಂಗಳಿಟ್ರೀಟ್ಟಮುಂ ಪಿಡಿಯೊಡು ಮುರಶುಂ | irungalitreettamum pidiyodu murasum | ற்ற → ಟ್ರ; nasal before its stop, and final m → ಂ |
| 7 | adirdalil alai kaḍal pōnṟuḻadeṅgum | அதிர்தலில் அலை கடல் போன்றுளதெங்கும் | ಅದಿರ್ದಲಿಲ್ ಅಲೈ ಕಡಲ್ ಪೋ**ನ್ರು**ಳದೆಂಗುಂ | adhirdhalil alai kadal pon**r**uladhengum | ன்ற → ನ್ರ (blue); nasal before its stop, and final m → ಂ |
| 8 | araṅgattammā! paḻḻi ezundaruḻāyē | அரங்கத்தம்மா! பள்ளி எழுந்தருளாயே | ಅರಂಗತ್ತಮ್ಮಾ! ಪಳ್ಳಿ ಎ**ಯುಂ**ದರುಳಾಯೇ | arangatthammaa! palli e**zh**undharulaaye | ழ → ಯ (red); nasal before its stop, and final m → ಂ |

Full split and Middle way, as the page shows them (two readings in the orange "or" form):

| # | Tamil, Full split | Kannada, Full split | Kannada, Middle way | English, Full split |
|---|---|---|---|---|
| 1 | கதிரவன் குண திசைச் சிகரம் வந் தணைந்தான் | ಕದಿರವನ್ ಕುಣ ದಿಶೈಚ್ ಚಿಗರಂ ವನ್ ದಣೈಂದಾನ್ | ಕದಿರವನ್ ಕುಣದಿಶೈ_ಚ್ಚಿ_ಗರಂ ವಂದಣೈಂದಾನ್ | kadhiravan kuna dhisaich chigaram van dhanaindhaan |
| 2 | கனை *அல்லது* கன இருள் அகன்றது காலை யம் பொழுதாய் | ಕನೈ *ಅಥವಾ* ಗನ ಇರುಳ್ ಅಗ**ನ್ರ**ದು ಕಾಲೈ ಯಂ ಪೊ**ಯು**ದಾಯ್ | ಕನೈ *ಅಥವಾ* ಗನ ಇರುಳ್ ಅಗ**ನ್ರ**ದು ಕಾಲೈಯಂ ಪೊ**ಯು**ದಾಯ್ | kanai *or* gana irul agan**r**adhu kaalai yam po**zh**udhaay |
| 3 | மது விரிந் தொழுகின மாமலர் எல்லாம் | ಮದು ವಿರಿನ್ ದೊ**ಯು**ಗಿನ ಮಾಮಲರ್ ಎಲ್ಲಾಂ | ಮದು ವಿರಿಂದೊ**ಯು**ಗಿನ ಮಾಮಲರ್ ಎಲ್ಲಾಂ | madhu virin dho**zh**ugina maamalar ellaam |
| 4 | வானவர் அரசர்கள் வந்து வந் தீண்டி | ವಾನವರ್ ಅರಶರ್ಗಳ್ ವಂದು ವನ್ ದೀಂಡಿ | ವಾನವರ್ ಅರಶರ್ಗಳ್ ವಂದು ವಂದೀಂಡಿ | vaanavar arasargal vandhu van dheendi |
| 5 | எதிர் திசை நிறைந்தனர் இவரொடும் புகுந்த | ಎದಿರ್ ದಿಶೈ ನಿ**ರೈಂ**ದನರ್ ಇವರೊಡುಂ ಪುಗುಂದ | ಎದಿರ್ದಿಶೈ ನಿ**ರೈಂ**ದನರ್ ಇವರೊಡುಂ ಪುಗುಂದ | edhir dhisai ni**r**aindhanar ivarodum pugundha |
| 6 | இருங்களிற்றீட்டமும் பிடியொடு முரசும் | ಇರುಂಗಳಿಟ್ರೀಟ್ಟಮುಂ ಪಿಡಿಯೊಡು ಮುರಶುಂ | ಇರುಂಗಳಿಟ್ರೀಟ್ಟಮುಂ ಪಿಡಿಯೊಡು ಮುರಶುಂ | irungalitreettamum pidiyodu murasum |
| 7 | அதிர்தலில் அலை கடல் போன்றுள தெங்கும் | ಅದಿರ್ದಲಿಲ್ ಅಲೈ ಕಡಲ್ ಪೋ**ನ್ರು**ಳ ದೆಂಗುಂ | ಅದಿರ್ದಲಿಲ್ ಅಲೈ ಕಡಲ್ ಪೋ**ನ್ರು**ಳದೆಂಗುಂ | adhirdhalil alai kadal pon**r**ula dhengum |
| 8 | அரங்கத்தம்மா! பள்ளி எழுந்தருளாயே | ಅರಂಗತ್ತಮ್ಮಾ! ಪಳ್ಳಿ ಎ**ಯುಂ**ದರುಳಾಯೇ | ಅರಂಗತ್ತಮ್ಮಾ! ಪಳ್ಳಿ ಎ**ಯುಂ**ದರುಳಾಯೇ | arangatthammaa! palli e**zh**undharulaaye |

The same pāsuram from the acharya.org letters (its own word split, no joining):

| # | acharya.org | Kannada | English |
|---|---|---|---|
| 1 | kadhiravan guNa thisaich sigaram vandhu aNaindhAn | ಕದಿರವನ್ ಗುಣ ತಿಸೈಚ್ ಸಿಗರಂ ವಂದು ಅಣೈಂದಾನ್ | kadhiravan guna thisaich sigaram vandhu anaindhaan |
| 2 | gana iruL aganRadhu kAlai ampozhudhAy | ಗನ ಇರುಳ್ ಅಗ**ನ್ರ**ದು ಕಾಲೈ ಅಂಪೊ**ಯು**ದಾಯ್ | gana irul agan**r**adhu kaalai ampo**zh**udhaay |
| 3 | madhu virindhu ozhugina mAmalar ellAm | ಮದು ವಿರಿಂದು ಒ**ಯು**ಗಿನ ಮಾಮಲರ್ ಎಲ್ಲಾಂ | madhu virindhu o**zh**ugina maamalar ellaam |
| 4 | vAnavar arasargaL vandhu vandhu INDi | ವಾನವರ್ ಅರಸರ್ಗಳ್ ವಂದು ವಂದು ಈಂಡಿ | vaanavar arasargal vandhu vandhu eendi |
| 5 | edhir thisai niRaindhanar ivaroDum pugundha | ಎದಿರ್ ತಿಸೈ ನಿ**ರೈಂ**ದನರ್ ಇವರೊಡುಂ ಪುಗುಂದ | edhir thisai ni**r**aindhanar ivarodum pugundha |
| 6 | irungkaLiRRITTamum piDiyoDu murasum | ಇರುಂಕಳಿಟ್ರೀಟ್ಟಮುಂ ಪಿಡಿಯೊಡು ಮುರಸುಂ | irunkalitreettamum pidiyodu murasum |
| 7 | adhirdhalil alai kaDal pOnRuLadhu enggum | ಅದಿರ್ದಲಿಲ್ ಅಲೈ ಕಡಲ್ ಪೋ**ನ್ರು**ಳದು ಎಂಗುಂ | adhirdhalil alai kadal pon**r**uladhu engum |
| 8 | aranggaththammA! paLLi ezhundharuLAyE | ಅರಂಗತ್ತಮ್ಮಾ! ಪಳ್ಳಿ ಎ**ಯುಂ**ದರುಳಾಯೇ | arangatthammaa! palli e**zh**undharulaaye |

## Pāsuram 2

| # | prapatti.com IAST | Tamil | Kannada | English | Rules used |
|---|---|---|---|---|---|
| 1 | kozuṅgoḍi mullaiyin kozu malaraṇavi | கொழுங்கொடி முல்லையின் கொழு மலரணவிக் | ಕೊ**ಯುಂ**ಗೊಡಿ ಮುಲ್ಲೈಯಿನ್ ಕೊ**ಯು** ಮಲರಣವಿ | ko**zh**ungodi mullaiyin ko**zh**u malaranavi | ழ → ಯ (red); nasal before its stop, and final m → ಂ |
| 2 | kūrndadu kuṇa tiśai mārudam iduvō | கூர்ந்தது குண திசை மாருதம் இதுவோ | ಕೂರ್ಂದದು ಕುಣ ತಿಶೈ ಮಾರುದಂ ಇದುವೋ | koorndhadhu kuna thisai maarudham idhuvo | nasal before its stop, and final m → ಂ |
| 3 | ezundana malar aṇai ppaḻḻikoṇḍannam | எழுந்தன மலர் அணை_ப்ப_ள்ளிகொண்டன்னம் | ಎ**ಯುಂ**ದನ ಮಲರ್ ಅಣೈ_ಪ್ಪ_ಳ್ಳಿಕೊಂಡನ್ನಂ | e**zh**undhana malar anai_pp_allikondannam | join pp… to the word before; ழ → ಯ (red); nasal before its stop, and final m → ಂ |
| 4 | īn pani nanainda tam iruñjiṟagudaṟi | ஈன் பனி நனைந்த தம் இருஞ்சிறகுதறி | ಈನ್ ಪನಿ ನನೈಂದ ತಂ ಇರುಂಜಿ**ರ**ಗುದ**ರಿ** | een pani nanaindha tham irunji**r**agudha**r**i | ற → ರ (blue); nasal before its stop, and final m → ಂ |
| | *half-verse gap* | | | | |
| 5 | vizuṅgiya mudalaiyin pilam purai pēzvāy | விழுங்கிய முதலையின் பிலம் புரை பேழ்வாய் | ವಿ**ಯುಂ**ಗಿಯ ಮುದಲೈಯಿನ್ ಪಿಲಂ ಪುರೈ ಪೇ**ಯ್ವಾ**ಯ್ | vi**zh**ungiya mudhalaiyin pilam purai pe**zh**vaay | ழ → ಯ (red); nasal before its stop, and final m → ಂ |
| 6 | veḻḻeyiṟuṟa adan viḍattinukkanuṅgi | வெள்ளெயிறுற அதன் விடத்தினுக்கனுங்கி | ವೆಳ್ಳೆಯಿ**ರುರ** ಅದನ್ ವಿಡತ್ತಿನುಕ್ಕನುಂಗಿ | velleyi**r**u**r**a adhan vidatthinukkanungi | ற → ರ (blue); nasal before its stop, and final m → ಂ |
| 7 | azuṅgiya ānaiyin arunduyar keḍutta | அழுங்கிய ஆனையின் அருந்துயர் கெடுத்த | ಅ**ಯುಂ**ಗಿಯ ಆನೈಯಿನ್ ಅರುಂದುಯರ್ ಕೆಡುತ್ತ | a**zh**ungiya aanaiyin arundhuyar keduttha | ழ → ಯ (red); nasal before its stop, and final m → ಂ |
| 8 | araṅgattammā! paḻḻi ezundaruḻāyē | அரங்கத்தம்மா! பள்ளி எழுந்தருளாயே | ಅರಂಗತ್ತಮ್ಮಾ! ಪಳ್ಳಿ ಎ**ಯುಂ**ದರುಳಾಯೇ | arangatthammaa! palli e**zh**undharulaaye | ழ → ಯ (red); nasal before its stop, and final m → ಂ |

Full split and Middle way, as the page shows them (two readings in the orange "or" form):

| # | Tamil, Full split | Kannada, Full split | Kannada, Middle way | English, Full split |
|---|---|---|---|---|
| 1 | கொழுங்கொடி முல்லையின் கொழு மல ரணவிக் | ಕೊ**ಯುಂ**ಗೊಡಿ ಮುಲ್ಲೈಯಿನ್ ಕೊ**ಯು** ಮಲ ರಣವಿ | ಕೊ**ಯುಂ**ಗೊಡಿ ಮುಲ್ಲೈಯಿನ್ ಕೊ**ಯು** ಮಲರಣವಿ | ko**zh**ungodi mullaiyin ko**zh**u mala ranavi |
| 2 | கூர்ந்தது குண திசை மாருதம் இதுவோ | ಕೂರ್ಂದದು ಕುಣ ತಿಶೈ ಮಾರುದಂ ಇದುವೋ | ಕೂರ್ಂದದು ಕುಣ ತಿಶೈ ಮಾರುದಂ ಇದುವೋ | koorndhadhu kuna thisai maarudham idhuvo |
| 3 | எழுந்தன மலர் அணைப் பள்ளி கொண் டன்னம் *அல்லது* கொள் அன்னம் | ಎ**ಯುಂ**ದನ ಮಲರ್ ಅಣೈಪ್ ಪಳ್ಳಿ ಕೊಣ್ ಡನ್ನಂ *ಅಥವಾ* ಕೊಳ್ ಅನ್ನಂ | ಎ**ಯುಂ**ದನ ಮಲರ್ ಅಣೈ_ಪ್ಪ_ಳ್ಳಿ ಕೊಂಡನ್ನಂ *ಅಥವಾ* ಕೊಳ್ ಅನ್ನಂ | e**zh**undhana malar anaip palli kon dannam *or* kol annam |
| 4 | ஈன் பனி நனைந்த தம் இருஞ்சிறகு தறி | ಈನ್ ಪನಿ ನನೈಂದ ತಂ ಇರುಂಜಿ**ರ**ಗು ದ**ರಿ** | ಈನ್ ಪನಿ ನನೈಂದ ತಂ ಇರುಂಜಿ**ರ**ಗುದ**ರಿ** | een pani nanaindha tham irunji**r**agu dha**r**i |
| 5 | விழுங்கிய முதலையின் பிலம் புரை பேழ் வாய் | ವಿ**ಯುಂ**ಗಿಯ ಮುದಲೈಯಿನ್ ಪಿಲಂ ಪುರೈ ಪೇ**ಯ್** ವಾಯ್ | ವಿ**ಯುಂ**ಗಿಯ ಮುದಲೈಯಿನ್ ಪಿಲಂ ಪುರೈ ಪೇ**ಯ್ವಾ**ಯ್ | vi**zh**ungiya mudhalaiyin pilam purai pe**zh** vaay |
| 6 | வெள்ளெயி றுற அதன் விடத்தினுக் கனுங்கி | ವೆಳ್ಳೆಯಿ **ರುರ** ಅದನ್ ವಿಡತ್ತಿನುಕ್ ಕನುಂಗಿ | ವೆಳ್ಳೆಯಿ**ರುರ** ಅದನ್ ವಿಡತ್ತಿನುಕ್ಕನುಂಗಿ | velleyi **r**u**r**a adhan vidatthinuk kanungi |
| 7 | அழுங்கிய ஆனையின் அருந்துயர் கெடுத்த | ಅ**ಯುಂ**ಗಿಯ ಆನೈಯಿನ್ ಅರುಂದುಯರ್ ಕೆಡುತ್ತ | ಅ**ಯುಂ**ಗಿಯ ಆನೈಯಿನ್ ಅರುಂದುಯರ್ ಕೆಡುತ್ತ | a**zh**ungiya aanaiyin arundhuyar keduttha |
| 8 | அரங்கத்தம்மா! பள்ளி எழுந்தருளாயே | ಅರಂಗತ್ತಮ್ಮಾ! ಪಳ್ಳಿ ಎ**ಯುಂ**ದರುಳಾಯೇ | ಅರಂಗತ್ತಮ್ಮಾ! ಪಳ್ಳಿ ಎ**ಯುಂ**ದರುಳಾಯೇ | arangatthammaa! palli e**zh**undharulaaye |

The same pāsuram from the acharya.org letters (its own word split, no joining):

| # | acharya.org | Kannada | English |
|---|---|---|---|
| 1 | kozhungkoDi mullaiyin kozhu malar aNavik | ಕೊ**ಯುಂ**ಕೊಡಿ ಮುಲ್ಲೈಯಿನ್ ಕೊ**ಯು** ಮಲರ್ ಅಣವಿಕ್ | ko**zh**unkodi mullaiyin ko**zh**u malar anavik |
| 2 | kUrndhadhu guNa thisai mArudham idhuvO | ಕೂರ್ಂದದು ಗುಣ ತಿಸೈ ಮಾರುದಂ ಇದುವೋ | koorndhadhu guna thisai maarudham idhuvo |
| 3 | ezhundhana malar aNaip paLLi koL annam | ಎ**ಯುಂ**ದನ ಮಲರ್ ಅಣೈಪ್ ಪಳ್ಳಿ ಕೊಳ್ ಅನ್ನಂ | e**zh**undhana malar anaip palli kol annam |
| 4 | Inpani nanaindha tham irunjchiRagu udhaRi | ಈನ್ಪನಿ ನನೈಂದ ತಂ ಇರುಂಚಿ**ರ**ಗು ಉದ**ರಿ** | eenpani nanaindha tham irunchi**r**agu udha**r**i |
| 5 | vizhunggiya mudhalaiyin pilam purai pEzh vAy | ವಿ**ಯುಂ**ಗಿಯ ಮುದಲೈಯಿನ್ ಪಿಲಂ ಪುರೈ ಪೇ**ಯ್** ವಾಯ್ | vi**zh**ungiya mudhalaiyin pilam purai pe**zh** vaay |
| 6 | veLLeyiRu uRa adhan viDaththinukku anunggi | ವೆಳ್ಳೆಯಿ**ರು** ಉ**ರ** ಅದನ್ ವಿಡತ್ತಿನುಕ್ಕು ಅನುಂಗಿ | velleyi**r**u u**r**a adhan vidatthinukku anungi |
| 7 | azhunggiya Anaiyin arunthuyar keDuththa | ಅ**ಯುಂ**ಗಿಯ ಆನೈಯಿನ್ ಅರುಂತುಯರ್ ಕೆಡುತ್ತ | a**zh**ungiya aanaiyin arunthuyar keduttha |
| 8 | aranggaththammA! paLLi ezhundharuLAyE | ಅರಂಗತ್ತಮ್ಮಾ! ಪಳ್ಳಿ ಎ**ಯುಂ**ದರುಳಾಯೇ | arangatthammaa! palli e**zh**undharulaaye |

