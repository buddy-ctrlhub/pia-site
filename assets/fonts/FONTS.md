# Pia site fonts — sources & licenses

Downloaded / copied on 2026-12-30. All fonts are served locally from this
folder; the site makes zero external font requests.

## Latin display — Bricolage Grotesque (SIL OFL 1.1)

Headings since 2026-12-30 (Alaa asked for a new heading face). Variable
font from google/fonts `ofl/bricolagegrotesque`, subset locally to
Latin/Latin-Ext/Cyrillic (OFL allows subsetting), served as woff2.
License text: `OFL-bricolage-grotesque.txt` beside the font.

| File | Family | Bytes | SHA-256 |
|---|---|---|---|
| `bricolage-grotesque-var.woff2` | Bricolage Grotesque variable 200-800 (headings) | 141924 | `78adeb3a9f6d6bf4d5039f3dd647fb9c97ff7d8f4c4932fb4cbdc8ce3c491f24` |

## Latin body — Satoshi (Fontshare, official API); Clash Display retired

- Source API: `https://api.fontshare.com/v2/css?f[]=clash-display@600,700&f[]=satoshi@400,500,700&display=swap`
  (the `@font-face` URLs it returned point to `cdn.fontshare.com`; the woff2
  files below are byte-identical downloads, unmodified — no subsetting, no
  format conversion, as the license requires).
- Publisher: Indian Type Foundry (ITF), via Fontshare. API metadata
  (`https://api.fontshare.com/v2/fonts`) lists both families with
  `license_type: itf_ffl`, version 1.0.
- License: **ITF Free Font License** (closed-source EULA, not OFL).
  Official text: https://www.fontshare.com/licenses/fs-1-1
  Plain-language summary of the binding terms: `LICENSE-fontshare-itf-ffl.txt`
  in this folder. Key points: free for personal and commercial use in any
  media, worldwide, unlimited period; **self-hosting on our own site via CSS
  `@font-face` is expressly permitted and recommended**; credit optional.
  Not allowed: modifying/subsetting/converting the font files, redistributing
  the files themselves, handing them to external contractors (they must get
  their own copy from Fontshare), or offering the fonts as a selectable
  option inside a tool/template service for third parties.

| File | Family / weight | Bytes | SHA-256 |
|---|---|---|---|
| `clash-display-600.woff2` | Clash Display 600 (headings) | 15284 | `e748ea11c49f39ae2375dce4fbda8dc971c5ca8b64ac8a838b5daba96f61a10a` |
| `clash-display-700.woff2` | Clash Display 700 (headings) | 14544 | `532795f825c5a28b807c0323e27939c638e6289d5870c05b962b6c0916407476` |
| `satoshi-400.woff2` | Satoshi 400 (body) | 25516 | `50dca57f0b77918e0fb7dac998c3f5ef6b0c2a29657da97658a04f98ac532fc5` |
| `satoshi-500.woff2` | Satoshi 500 (body) | 25596 | `af02a72246f53ad49c44a591921edbd39ec8258a03d8cc2e0532aa1e497e85b4` |
| `satoshi-700.woff2` | Satoshi 700 (body) | 25328 | `353a7fbfb4475f0c31470a7449226006cb64211c71055ca9db860a8acdaa9f68` |

## Arabic — SIL Open Font License 1.1 (local copies)

Copied unchanged from `~/workspace/pia-digital-person-review/site/fonts/`
(Alaa's own OFL collection). Each family's full OFL 1.1 text is beside the
fonts as `OFL-<family>.txt` and travels with them, as the OFL requires.

| Files | Family | License file |
|---|---|---|
| `cairo-arabic-var.woff2` | Cairo (variable) | `OFL-cairo.txt` |
| `tajawal-arabic-400.woff2`, `tajawal-arabic-700.woff2` | Tajawal | `OFL-tajawal.txt` |
| `almarai-arabic-400.woff2`, `almarai-arabic-700.woff2` | Almarai | `OFL-almarai.txt` |
| `rubik-arabic-var.woff2` | Rubik (variable, Arabic subset) | `OFL-rubik.txt` |
| `el-messiri-arabic-var.woff2` | El Messiri (variable) | `OFL-el-messiri.txt` |
| `lateef-arabic-400.woff2` | Lateef | `OFL-lateef.txt` |
| `reem-kufi-arabic-var.woff2` | Reem Kufi (variable) | `OFL-reem-kufi.txt` |
| `ibm-plex-sans-arabic-arabic-400.woff2`, `-700.woff2`, `ibm-plex-sans-arabic-latin-400.woff2`, `-700.woff2` | IBM Plex Sans Arabic | `OFL-ibm-plex-sans-arabic.txt` |
| `noto-kufi-arabic-arabic-var.woff2` | Noto Kufi Arabic (variable) | `OFL-noto-kufi-arabic.txt` |
| `noto-naskh-arabic-arabic-var.woff2` | Noto Naskh Arabic (variable) | `OFL-noto-naskh-arabic.txt` |

## Which font where (`assets/style.css`)

- Headings: Bricolage Grotesque, falling through to the page's Arabic face.
- Body text: Satoshi, falling through to the page's Arabic face.
- One Arabic face per page via `body[data-page]` (`--font-page`):
  home/contact → Cairo · features → Tajawal · calls/telephony → Almarai ·
  plans/pricing → Rubik · about → El Messiri · story → Lateef ·
  game → Reem Kufi · faq/help → IBM Plex Sans Arabic ·
  download/app → Noto Kufi Arabic · privacy/legal/terms → Noto Naskh Arabic ·
  root → El Messiri.

## Chosen pair from Alaa's schriften collection (2026-12-30)

Alaa pointed at https://buddy-ctrlhub.github.io/schriften/ and asked for a
pair from there for Arabic and foreign text. The page itself could not be
read as text in this environment, so the choice was made from the same
collection already hosted here (his ten Arabic OFL families):

- **Headings, foreign and Arabic: Rubik.** Rounded corners and a soft,
  calm voice match the pixel dove and the live-call idea without looking
  childish. One family covers Latin, Cyrillic and Arabic, so headings keep
  one character in all eight languages. Arabic subset was already local
  (`rubik-arabic-var.woff2`); Latin/Cyrillic variable subset added
  2026-12-30 from google/fonts `ofl/rubik`, subset locally (OFL allows it):
  `rubik-latin-cyrillic-var.woff2`, 59856 bytes,
  SHA-256 `5945220ff697dac0b447113e14f257570c11d5ba844016bef3ea84daa202a717`.
  License: `OFL-rubik.txt`.
- **Body text: IBM Plex Sans Arabic.** Quiet, readable at phone sizes,
  Arabic and Latin in one family; files and `OFL-ibm-plex-sans-arabic.txt`
  were already local. Satoshi stays as fallback, and each page keeps its
  own Arabic display face for Arabic glyphs in headings.

Bricolage Grotesque and Clash Display files remain in the folder, unused
by the stylesheet.
