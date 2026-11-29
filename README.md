<p align="center">
  <img src="icon.png" alt="Oʻzbekcha Kirill Q icon" width="128" height="128">
</p>

# Oʻzbekcha Kirill Q — macOS klaviatura terilmasi

Apple’ning standart **Turkish Q (`Turkish-QWERTY-PC`)** joylashuvi asosida yaratilgan **oʻzbek kirill** macOS klaviatura terilmasi.

## 1. Turkcha Q bilan tabiiy mos tushadigan 28 ta harf

| Turkcha Q | Kirill | Turkcha Q | Kirill | Turkcha Q | Kirill | Turkcha Q | Kirill |
|---|---|---|---|---|---|---|---|
| `A` | `А` / `а` | `G` | `Г` / `г` | `M` | `М` / `м` | `T` | `Т` / `т` |
| `B` | `Б` / `б` | `Ğ` | `Ғ` / `ғ` | `N` | `Н` / `н` | `U` | `У` / `у` |
| `Ç` | `Ч` / `ч` | `H` | `Ҳ` / `ҳ` | `O` | `О` / `о` | `V` | `В` / `в` |
| `D` | `Д` / `д` | `J` | `Ж` / `ж` | `Ö` | `Ў` / `ў` | `X` | `Х` / `х` |
| `E` | `Е` / `е` | `K` | `К` / `к` | `P` | `П` / `п` | `Y` | `Й` / `й` |
| `F` | `Ф` / `ф` | `L` | `Л` / `л` | `Q` | `Қ` / `қ` | `Z` | `З` / `з` |
| `Ş` | `Ш` / `ш` | `R` | `Р` / `р` | `S` | `С` / `с` | `I` (`ı`/`I`) | `И` / `и` |

## 2. Mos kelmaydigan 7 ta harf va qoʻshimcha `Щ`, `Ы`

| Turkcha Q tugmasi | Keycode | Oddiy | Shift / Caps Lock | Option | Shift + Option |
|---|---:|---|---|---|---|
| `C` | `8` | `ц` | `Ц` | — | — |
| `"` / `é` (`1` dan chapda) | `10` | `ъ` | `Ъ` | `ь` | `Ь` |
| `W` | `13` | `я` | `Я` | — | — |
| `Ü` | `30` | `ю` | `Ю` | `«` | `»` |
| `i` / `İ` | `39` | `э` | `Э` | — | — |
| `O` | `31` | `о` | `О` | `ё` | `Ё` |
| `Ş` | `41` | `ш` | `Ш` | `щ` | `Щ` |
| `ı` / `I` | `34` | `и` | `И` | `ы` | `Ы` |

## 3. Tinish belgilari, qoʻshtirnoqlar va kirill belgilari

| Belgi | Tugma | Izoh |
|---|---|---|
| `!` (undov) | `Shift + 1` | Turkcha Q dagi oʻz joyida |
| `'` (apostrof) | `Shift + 2` | Turkcha Q dagi oʻz joyida |
| `"` (oddiy qoʻshtirnoq) | `Shift + 3` | `'` bilan yonma-yon (`^` belgisi `Option + H` da) |
| `?` (soʻroq) | `Shift + *` (`0` dan oʻngda) | Turkcha Q dagi oʻz joyida |
| `,` / `;` va `.` / `:` | `,` / `.` va `Shift` | Turkcha Q dagi oʻz joyida |
| `-` / `_` | `-` / `Shift + -` | Turkcha Q dagi oʻz joyida |
| `«` / `»` (kirillcha qoʻshtirnoq) | `Option + Ü` / `Shift + Option + Ü` | Asosiy tipografik qoʻshtirnoqlar |
| `“` / `”` (boshqa qoʻshtirnoq) | `Option + Ğ` / `Shift + Option + Ğ` | Qoʻshimcha qoʻshtirnoqlar |
| `№` (nomer) | `Shift + Option + 3` | `Option + 3` dagi `#` bilan bir tugmada |
| `—` (uzun tire) | `Shift + Option + *` | Turkcha Q dagi oʻz joyida |
| `–` (qisqa tire) | `Option + ,` | Vergul tugmasida |
| `…` (uch nuqta) | `Option + .` | Nuqta tugmasida |

> **Texnik qulayliklar:**
> - **`⌘` (Command) qisqa tugmalari:** `⌘C`, `⌘V`, `⌘X`, `⌘A`, `⌘Z`, `⌘S` va boshqa barcha `Command` kombinatsiyalari kirill rejimida ham bexato ishlashi uchun `Command` qatlami lotincha Turkcha Q ga bogʻlangan.
> - **Oʻlik tugmalarsiz:** Kirill yozuviga xalaqit beradigan lotin oʻlik tugmalari (`^`, `~`, `¨`, `´`) olib tashlangan.

## Oʻrnatish (macOS)

```bash
git clone https://github.com/Kinjobek/OzbekchaKirillQ-macOS.git
cd OzbekchaKirillQ-macOS
chmod +x install.sh
./install.sh
```

Skript `OzbekchaKirillQ.bundle` faylini `~/Library/Keyboard Layouts` papkasiga oʻrnatadi.

Soʻngra:
1. **System Settings → Keyboard → Text Input → Input Sources → Edit… → `+`**
2. **Uzbek** (yoki **Others**) boʻlimidan **Oʻzbekcha Kirill Q** (*Uzbek Cyrillic Q*) ni tanlang.
3. Agar roʻyxatda yoki menyu panelida ikonka darhol koʻrinmasa, macOS’dan chiqib qayta kiring (**Log Out → Log In**).

## Qayta yigʻish (Build)

```bash
python3 generate_icon.py
python3 build_layout.py
```

## Litsenziya

[MIT](LICENSE)
