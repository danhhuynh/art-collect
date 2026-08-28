# art-collector

Sinh thẻ bài art. Ảnh do **image API** sinh, khung thẻ render bằng
**HTML/CSS + Playwright**. Ba trục độc lập: **Lục Đạo** (giới) × **Ngũ Hành** (hệ)
× **Rarity** (độ hiếm).

Ngôn ngữ in trên thẻ: **EN hoặc 中文**, chọn bằng field `lang`. Không có tiếng Việt
trên hình — tiếng Việt chỉ tồn tại trong code/README.

Design là **bia đá / tranh trục 立軸**, cố ý không giống layout Pokémon: tên chạy
dọc rail phải, chỉ số máu là **con dấu son 印章**, ảnh nằm sau **vòm nguyệt môn
月洞門**, luật in trên **giấy kinh kẻ dòng**, và từ vựng luật cũng khác hẳn.

## Cài

```bash
uv sync
uv run playwright install chromium
```

## Ảnh

Không có AI ở local, không gọi image API. Bạn tự sinh ảnh ở đâu tuỳ ý (Gemini,
Midjourney, ComfyUI…) rồi **thả file vào `gen-art/`**.

**Cách nhanh nhất — 1 prompt cho cả bộ:**

```bash
uv run collect brief          # -> gen-art/BRIEF.md
```

Mở file đó, copy hết, dán vào Gemini / ChatGPT (loại chat sinh được ảnh). Nó
liệt kê luật chung **một lần** rồi 23 dòng cho 23 thẻ, mỗi dòng có sẵn tên file
và kích thước. Sinh xong tải về đúng tên → thả hết vào `gen-art/` → `collect gen`.

Luật chung viết một lần là chủ ý: lặp style 23 lần thì model trôi dần, cả bộ
mất đồng nhất.

**Hoặc từng thẻ một:**

```bash
uv run collect prompt ksitigarbha                 # prompt đầy đủ + kích thước cần
uv run collect prompt ksitigarbha --for gemini    # Gemini / Imagen / GPT-image
uv run collect prompt ksitigarbha --for midjourney # 1 dòng + --ar --no
uv run collect prompt ksitigarbha --for flux      # Flux (không có negative prompt)
uv run collect prompt                             # in prompt cho toàn bộ bộ thẻ
```

Prompt được ráp thành **6 khối có nhãn** thay vì nhồi keyword — model đời mới
(Gemini, Imagen, GPT-image, MJ v7) làm theo chỉ dẫn có cấu trúc tốt hơn nhiều:

| Khối | Vai trò |
|---|---|
| dòng mở | loại ảnh + mô tả nhân vật (`art_prompt` trong YAML) |
| **Subject** | thuộc đạo nào → style prompt của đạo đó |
| **Composition** | *quan trọng nhất* — chủ thể giữa khung, đầu ở 1/3 trên, chừa 12% lề, **không để gì quan trọng ở 2 góc trên** (vòm cắt mất), không cắt tay/vũ khí |
| **Style** | house style khoá cứng cho cả bộ — 23 thẻ mỗi thẻ đẹp một kiểu vẫn là bộ xấu |
| **Lighting** | nhân vật sáng nhất, nền tối hơn 1–2 stop, **1/3 dưới phải tối và trống** để đè chữ lên |
| **Palette / Finish** | ngũ hành + rarity |
| **Exclude** | cấm chữ, watermark, viền, layout thẻ |

Cỡ ảnh và độ gần của khung thay đổi theo rarity: NORMAL bán thân → ULTRA RARE
toàn thân có cả bối cảnh.

### Sửa khi ảnh ra không dùng được

| Triệu chứng | Cách sửa |
|---|---|
| đầu/vũ khí bị vòm cắt | thêm `zoom out, more headroom` vào `art_prompt` |
| chữ Hán bịa xuất hiện trong ảnh | model phớt lờ Exclude — thêm `plain cloth, no inscriptions` |
| đáy ảnh rối, chữ khó đọc | thêm `empty dark foreground, mist at the bottom` |
| cả bộ lệch tông | đừng sửa từng thẻ — sửa `HOUSE` trong `prompt.py` |
| nhân vật lệch tâm | thêm `symmetrical, dead-centre composition` |
| quá "AI bóng loáng" | thêm `visible brush texture, matte finish` vào `HOUSE` |

Đặt tên file theo id thẻ (`gen-art/ksitigarbha.png`), hoặc trỏ thẳng trong YAML:

```yaml
art_file: Gemini_Generated_Image_9od2cw9od2cw9od2.png
```

Nhận `.png .jpg .jpeg .webp`. Chưa có ảnh thì `gen` vẫn render khung và in ra
kích thước cần.

`DEEPSEEK_API_KEY` (tuỳ chọn) chỉ dùng cho `collect describe` — nhờ DeepSeek
viết `art_prompt`, không sinh ảnh.

## Dùng

```bash
uv run collect gen ksitigarbha --no-art   # chỉ khung, bỏ qua gen-art/
uv run collect gen ksitigarbha            # lồng ảnh gen-art/ vào khung
uv run collect gen                        # tất cả thẻ trong cards/
uv run collect pack --seed 42             # mở booster 5 thẻ
uv run collect gallery                    # out/index.html
uv run collect new long_vuong --realm thien --element thuy
uv run collect describe long_vuong --write   # DeepSeek viết art_prompt vào YAML
uv run collect prompt ksitigarbha         # xem prompt đã ráp
```

## Ngôn ngữ

`lang: en` hoặc `lang: zh` quyết định chữ nào in to. Ngôn ngữ còn lại tự động
chạy dọc rail bên phải, nên thẻ luôn song ngữ.

```yaml
lang: zh
name:     {en: NINE-TAILED FOX, zh: 九尾狐}
subtitle: {en: WARDEN OF THE GREEN MOUNTAIN, zh: 青丘之主}
attacks:
  - name: {en: Foxfire Veil, zh: 狐火障}
    text: {en: Swap this card with one on your bench., zh: 與後備區一牌互換。}
```

Thiếu một ngôn ngữ thì tự fallback sang ngôn ngữ kia, thẻ vẫn render.

## Từ vựng luật

Cố ý **không** dùng thuật ngữ của Pokémon (HP / Level / Stage / Weakness /
Resistance / Retreat) — cùng cơ chế, khác chữ:

Dùng chữ của tín ngưỡng dân gian, không dùng chữ game chung chung:

| Cơ chế | EN | 中文 | Ý nghĩa |
|---|---|---|---|
| máu | LIFESPAN | 陽壽 | tuổi dương ghi trong sổ địa phủ |
| cấp | MERIT | 道行 | đạo hạnh tu được |
| giai đoạn | TRIAL | 劫 | kiếp nạn phải qua mới thăng |
| khắc (×2) | CLASH | 剋 | hành khắc mình |
| kháng (−30) | WARD | 護 | hộ thân |
| rút lui | ESCAPE | 遁 | phép độn (土遁, 遁甲) |

## Bộ nhân vật (canon)

Rarity **là** thứ bậc trong đạo, không phải nhãn dán: mạnh hơn ⇒ hiếm hơn.

| Rarity | Là ai trong đạo | Level | Số chiêu |
|---|---|---|---|
| NORMAL | tốt/lính/vong nhỏ, chưa có danh | 2–3 | 1 |
| RARE | có danh, có phép riêng | 5–6 | 2 |
| SUPER RARE | thủ lĩnh, phán quan, đại yêu | 8–9 | 2 |
| ULTRA RARE | **chủ của đạo đó** — mỗi đạo chỉ một | 10 | 2 |

Ngũ hành không random: mỗi đạo có `elements` hợp lý trong `taxonomy.py`
(A-tu-la = kim/hoa, Súc sinh = mộc/thổ/thuỷ…), `collect new` chỉ roll trong đó.

| 六道 | NORMAL | RARE | SUPER RARE | ULTRA RARE |
|---|---|---|---|---|
| 天人 CELESTIAL | 金童 Jade Boy | 織女 Weaver Maid | 九天玄女 Dark Lady | 地藏王 Kṣitigarbha |
| 阿修羅 ASURA | 修羅卒 Footman | 夜叉 Yaksha | — | 阿修羅王 Asura King |
| 人間 MORTAL | 更夫 Night Watchman<br>靈媒 Spirit Medium | 道士 Daoist Exorcist | 城隍 City God | — |
| 畜生 BEAST | 山魈 Mountain Imp | 九尾狐 Nine-Tailed Fox | 白蛇 White Serpent | 龍王 Dragon King |
| 餓鬼 WRAITH | 遊魂 Drifting Soul<br>餓鬼 Hungry Ghost | 焰口 Flaming Mouth | 鬼子母 Mother of Demons | — |
| 地獄 INFERNAL | 牛頭 Ox-Head | 馬面 Horse-Face | 閻羅王 Yama | 酆都大帝 Fengdu Emperor |

Tên EN: nhân vật nào **có tên riêng đã dùng trong tiếng Anh** thì lấy tên đó
(HĀRĪTĪ, KṢITIGARBHA, YAMA, YAKSHA, ZHINÜ, XUANNÜ, CHENGHUANG, BAI SUZHEN,
VEMACITRIN, FENGDU DADI), không tự dịch chữ từ tiếng Trung. Chỉ nhân vật vô danh
(更夫, 遊魂, 修羅卒…) mới dùng cụm mô tả. Phần mô tả đi vào `subtitle`.

Liên kết giữa các thẻ nằm ở chiêu chứ không chỉ ở chỉ số: 道士 đánh thêm 40 vào
đạo 餓鬼; 牛頭 khoá 遁 của đối thủ rồi 馬面 kéo thẻ ra xử; 龍王 và 鬼子母 đều hồi
氣 cho toàn quân nhưng một bên là mưa, một bên là lời thề.

Chỉ số **không viết tay**: `hp` và `damage` lấy từ
`expected_hp/expected_damage(realm, rarity, level)` × hệ số phí chiêu, nên thêm
thẻ mới vẫn cân. `pytest` fail nếu có thẻ lệch budget quá 25%.

## Sửa khung & gen lại

Vòng lặp sửa khung (không gọi API, ~2s/thẻ):

```bash
uv run collect gen ksitigarbha --no-art && open out/cards/ksitigarbha.png
```

Muốn thử nhanh nhiều giá trị: mở `out/.html/<id>.html` bằng Chrome rồi chỉnh
trong DevTools, ưng thì chép số về `templates/card.css`. (CSS được inline lúc
render nên refresh không tự lấy CSS mới — phải chạy lại `gen`.)

Sửa gì ở đâu — tất cả trong [card.css](src/art_collector/templates/card.css):

| Muốn | Selector |
|---|---|
| to/nhỏ tên chính | `.title` (zh: `.card[data-lang="zh"] .title`) |
| tên phụ / phụ đề / dòng type | `.alt` / `.sub` / `.under` |
| con dấu máu | `.seal`, `.seal-num`, `.seal-mark` |
| khoảng trên đầu thẻ | `.stage` padding-top |
| khoảng giữa các khối | `.body` gap |
| mây như ý | `.collar` (width/height/top) |
| cuộn thư 4 góc | `.curl` |
| khung ảnh, độ cong vòm | `.gate` border-radius / box-shadow |
| huy hiệu RANK | `.rank` |
| token trong ảnh | `.tokens`, `.token i` |
| bảng chiêu | `.sutra`, `.rite-name`, `.rite-text`, `.rite-dmg` |
| dải BANE/WARD/SHIFT | `.relations` |
| chất liệu theo rarity | `.card[data-rarity="..."]` → `--metal`, `--plank`, `--key` |

Đổi bố cục (dời khối đi chỗ khác) thì sửa
[card.html.j2](src/art_collector/templates/card.html.j2). Ornament cong nằm ở
khối `<defs>` đầu file.

Sửa **nội dung** thẻ: `cards/<id>.yaml`. Thêm thẻ mới: `uv run collect new <id>`.

Thay ảnh: ghi đè file trong `gen-art/` rồi chạy lại `gen`. Không có cache —
mỗi lần `gen` là đọc lại file.

```bash
uv run collect gen ksitigarbha
uv run collect gallery && open out/index.html
```

## Phân loại

**Lục Đạo** — `thien` (Tiên), `a_tu_la` (A-tu-la), `nhan` (Người),
`suc_sinh` (Yêu), `nga_quy` (Ma), `dia_nguc` (Quỷ). Mỗi giới đổi style prompt
và bias HP/damage.

**Ngũ Hành** — `kim` `moc` `thuy` `hoa` `tho`. Vòng khắc
`Kim → Mộc → Thổ → Thủy → Hỏa → Kim`. **Weakness/Resistance suy ra từ vòng này**,
không khai báo trong YAML.

**Rarity** — độ đẹp tăng dần ở cả 3 chỗ: model AI, khung thẻ, ngân sách chỉ số.

| | Cạnh dài ảnh | Chất liệu bia | Hiệu ứng | Budget | Drop |
|---|---|---|---|---|---|
| NORMAL | 1024 | gỗ mộc | — | ×1.00 | 70% |
| RARE | 1152 | men ngọc (celadon) | sheen | ×1.15 | 22% |
| SUPER RARE | 1440 | đồng mạ vàng, full-art | holo + vân mây | ×1.35 | 7% |
| ULTRA RARE | 1600 | sơn mài đen + vàng lá, full-art | holo + motes + số seri | ×1.60 | 1% |

## Ghi chú

- **Không dùng negative prompt.** Model distilled chạy guidance = 1, negative
  prompt vô tác dụng — mọi thứ cần loại trừ phải viết dạng khẳng định trong
  `prompt.py:BASE`.
- Ảnh sinh **theo frame**: trước khi gọi API, `render.art_size()` mở khung trong
  Chromium và **đo đúng ô ảnh** (`.art`, hoặc cả `.card` với full-art), rồi sinh
  ảnh theo đúng tỉ lệ đó (làm tròn bội số 16). Ô ảnh không cố định — thẻ 1 attack
  chừa lỗ cao hơn thẻ 2 attack — nên đo vẫn đúng khi bạn sửa CSS.
- Cùng `seed` + cùng prompt ⇒ cùng ảnh (nếu provider tôn trọng seed). Đổi bất cứ
  gì trong prompt/size/provider sẽ tự invalidate cache (`out/art/.cache.json`).
- Khung thẻ là **HTML/CSS** (`templates/card.css`) — sửa design không đụng Python.
- Chỉ dùng `urllib` stdlib để gọi API: 3 cái POST JSON, không cần thêm dependency.
