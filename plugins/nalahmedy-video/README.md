# nalahmedy-video

بلقن مونتاج نايف الأحمدي لـClaude Code.

## التثبيت (مستخدم جديد)

**1) البرامج** (ويندوز، من PowerShell، مرة وحدة):

```powershell
winget install -e --id Git.Git
winget install -e --id Python.Python.3.12
winget install -e --id OpenJS.NodeJS.LTS
winget install -e --id Gyan.FFmpeg
winget install -e --id Google.Chrome
```

على ماك (بايثون 3.13، لأن `brew install python` يعطي 3.15 وبعض المكتبات ما تدعمه بعد):

```bash
brew install git python@3.13 node ffmpeg
brew install --cask google-chrome
echo 'export PATH="$(brew --prefix python@3.13)/libexec/bin:$PATH"' >> ~/.zprofile
```

بعدها افتح طرفية جديدة وClaude Code من جديد.

**لينكس (Ubuntu/Debian)** — من الطرفية (لو أنت root احذف `sudo`):

```bash
sudo apt update
sudo apt install -y git python3 python3-pip ffmpeg nodejs npm fonts-noto-color-emoji wget
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo apt install -y ./google-chrome-stable_current_amd64.deb
```

لا تستخدم `apt install chromium`: نسخة snap ما تشتغل مع البلجن. على لينكس وماك الأمر `python3` بدل `python`. لو طلعت رسالة `externally-managed-environment` فـ`setup_check.py --install` يثبت المكتبات لحسابك فقط (`--user`).

**2) البلجن** (داخل Claude Code):

```
/plugin marketplace add nalahmedy9005-ui/nalahmedy-plugins
/plugin install nalahmedy-video@nalahmedy-plugins
```

**3) المكتبات:** أعد تشغيل Claude Code وقل له: **جهّز البلجن**. يفحص الناقص ويثبته بعد موافقتك (`setup_check.py`). أول تفريغ صوتي ينزّل نموذج Whisper من الإنترنت.

خطوط تجارية ما تنشحن مع البلجن. بدونها يستخدم Cairo المجاني.

## السكلات

- **cinematic-video** — تيزر/مونتاج سينمائي لتصوير البوكيت 3 (شريط بحث، كشيدة تنضم، ذرات، حلقة تحميل، غطسة، دروب على الإيقاع، قلتش).
- **claude-reacts** — للشروحات: كلود يطلع ويرد بإيموجي لما تذكره.

الوجهات: **كاب كت** (مشروع قابل للتعديل) · **دافنشي** (سكربت تايملاين) · **بالكود** (MP4).

```
python engine/nv.py check|stills|overlays|preview|capcut|resolve plan.json
```
يحتاج: Python 3، ffmpeg (فيه prores_ks)، Node + puppeteer-core، كروم/إيدج، faster-whisper (للتفريغ والفحص).

## سكلات الريل والموشن والبودكاست

- **video-ad-editor** — ريل أو إعلان 9:16 من فيديو كلام: قص السكتات، كابشن عربي بتوقيت الكلمة، موشن قرافيكس.
- **motion-video** — فيلم موشن 3D من نص، وشرح موقع أو تطبيق داخل آيفون أو ماك بوك.
- **instagram-carousel** — بوست إنستقرام 1080×1440: أول شريحة صورة هوك فيها صورتك، فيديوهات موشن بمؤثرات صوتية، وآخر شريحة بطاقة دعوة.
- **podcast-video** — بودكاست ومقابلات: ريلات من الحلقة أو الحلقة كاملة 16:9.
- **montage-video** — مونتاج مقاطع بلا كلام على الإيقاع.
- **thumbnail-video** — كفر الريل وثمبنيل يوتيوب.
- **capcut-video** — مشروع قابل للتعديل داخل كاب كت (ويندوز وماك).
- **davinci-video** — تايملاين قابل للتعديل داخل دافنشي ريزولف.

الرخص: ملف LICENSE.


## جديد 2.2
- سكل **explainer-video**: شرح طويل بدافنشي — مربع كام وجسمك طالع من فوقه (pop-out)، شاشة كبيرة بزوم ناعم، هوك من نفس الفيديو قدّام، شاشة «كواليس» بالنهاية (REC + عداد)، فيديو الجوال داخل إطار آيفون، تلوين من باور جريد دافنشي حقك.
- محرّك الرسوم محدّث لآخر نسخة (بطاقات الأرقام، الهوك، الأيقونات، زر الاشتراك...) + مسافة أوضح بين سطر العنوان والصندوق البرتقالي.

## حزمة النشر
- **video-publishing-kit** — بعد اكتمال أي فيديو جديد: عناوين ووصف وتاقات، نسخة قصيرة لإنستقرام وتيك توك، وبرومبتات الصور المصغرة بهويتك. نصوص فقط، بلا توليد وسائط ولا API مدفوع.
- **ai-presenter-character** — شخصية مقدّم من صورتك تُحفظ داخل مشروعك، مع تحريك 2.5D مجاني ومحلي: تنفس وميلان وParallax وعنصر جانبي. اختيارية، ولا تقدم حركة شفاه أو أصابع طبيعية، وليست نموذج 3D حقيقيًا.

## دعم الأنظمة والإعدادات

لا يلزم كرت NVIDIA. جُرّبت الإضافة على Windows، ويُختبر التثبيت ورندر فيديو وكفر قصيرين آليًا على macOS وUbuntu (بلا دافنشي ولا كاب كت). التفاصيل والمتغيرات في [references/platform-support.md](references/platform-support.md).

## هوية مشروعك
خطوط الهوية: `display_font` للعناوين، `support_font` للمساندة، `caption_font` للكابشن (اختياري، وإلا المساند)، `latin_font` للحروف الإنجليزية الناقصة من خط العناوين (اختياري، وإلا Inter المشحون بنفس الثقل والحجم).

ضع `brand.json` بمجلد المشروع (أو `~/.nalahmedy-video/brand.json` مع `"folders"` أو `"projects"`):

```json
{"palette": {"bg": "#101318", "ink": "#F4F6FA", "acc": "#4F8CFF", "clay": "#2F5FD0", "hi": "#9CC0FF", "mut": "#8A93A3"},
 "display_font": "اسم ملف الخط", "name": "", "handle": "",
 "publish": {"telegram": "", "socials": [], "person_terms": []}}
```

بدون ملف هوية يشتغل كل شيء بتصميم محايد. `python engine/brand.py --dir <المجلد>` يعرض الهوية المطبقة.
