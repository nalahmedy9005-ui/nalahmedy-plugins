# دعم الأنظمة

مبني على فحص الكود واختبارات Windows. **على macOS نجح التثبيت ومحرك الموشن والكفر في اختبار آلي (2.33.0)، ولم يُختبر غيرها**، فكل ما يخص macOS هنا متوقع وغير مؤكد إلا إذا ذُكر خلاف ذلك.

| الوظيفة | Windows | macOS | يحتاج |
|---|---|---|---|
| `ai-presenter-character` (2.5D) | مختبرة | متوقعة، غير مختبرة | Python وnumpy وOpenCV وPillow وffmpeg، و`rembg` أو قناع جاهز |
| `video-publishing-kit` و`surgical-fix` | تعليمات نصية | تعليمات نصية | لا شيء خاص، لكن إصلاح دافنشي يحتاج دافنشي |
| `video-ad-editor` و`motion-video` و`montage-video` و`podcast-video` و`thumbnail-video` | يدعمها الكود بحدود `video-ad-editor/references/windows.md` | صُممت أصلًا لماك، غير مختبرة في هذه النسخة | Python وNode وffmpeg وChrome أو Edge |
| `cinematic-video` و`claude-reacts` | جُرّبت سابقًا | الكود يعرف مسارات ماك، غير مختبرة | كما سبق، و`NV_`/`CHROME_PATH` عند الحاجة |
| `davinci-video` و`explainer-video` | جُرّبت على مشاريع نايف | Fusion مسارات ومرمّز جاهزة، غير مختبرة | دافنشي ريزولف ستوديو 21.1+ وأدواته |
| الكلام خلف الشخص، وأنماط القص الثلاثة، ومحوّل HDR | غير مدعومة | ماك فقط (Vision وswiftc) | Xcode Command Line Tools |
| التسجيل عبر `rec.sh` و`rec_screen.sh` و`go.sh` و`focus.ps1` | **Windows فقط** | غير مدعوم، ويتوقف برسالة | ffmpeg وPowerShell وGit Bash |

## الأداء وكرت الشاشة

لا يلزم كرت NVIDIA. تختار السكربتات `h264_videotoolbox` في ماك إذا عمل، ثم `h264_nvenc` إذا عمل فعليًا، ثم `libx264`. وتستخدم faster-whisper والقص كرت CUDA عند توفره، وإلا تعمل على المعالج بسرعة أقل بكثير. `onnxruntime-gpu` اختياري، و`onnxruntime` العادي يكفي.

## الإعدادات

| المتغير | المعنى | الافتراضي |
|---|---|---|
| `NV_WORK_DIR` | مجلد الشغل | `C:/nvwork` في ويندوز إن وُجد، وإلا المجلد الحالي |
| `NV_SRC_DIR` | مجلد التصوير | `C:/nvwork_src` في ويندوز إن وُجد، وإلا المجلد الحالي |
| `NV_EDIT_DIR` | مجلد مشروع `screencast` | المجلد الحالي |
| `NV_SFX_DIR` | مجلد المؤثرات الصوتية، ولا تُشحن مع الإضافة | يتوقف برسالة |
| `NV_FINAL_OUT` | الفيديو النهائي في `final.py` | `final_4K.mp4` |
| `NV_MOTION_DIR` | محرك الموشن | داخل الإضافة |
| `NV_H264` | فرض مرمّز، مثل `libx264` | يُختار تلقائيًا |
| `NV_FONT` | ملف خط للرسوم | خط النظام |
| `NV_FONT` في الكابشن وبطاقة النهاية | ملف الخط العربي | أول خط موجود في `~/.nalahmedy/fonts` أو خطوط النظام (`display.otf` أو `display.ttf` أو KOMission أو تجارب)، ثم Cairo المشحون |
| `NV_FONTS_DIR` | مجلد خطوطك | `~/.nalahmedy/fonts` |
| `NV_CAP_SIZE` | حجم خط الكابشن | 104، واللوحة تصغر لحالها لو السطر طويل |
| `NV_REC_WINDOW` | عنوان النافذة في `rec.sh` | نافذة DaVinci Resolve 21.1.1 |
| `CHROME_PATH` | مسار المتصفح | يُكتشف تلقائيًا |

## ملفات يوفرها المستخدم

- خط العناوين الخاص بك: ضعه باسم `display.otf` أو `display.ttf` في `~/.nalahmedy/fonts`. لا تُشحن خطوط تجارية مع الإضافة، وعند غياب خطك يُستخدم Cairo المجاني (OFL).
- المؤثرات الصوتية، وتتوقع سكربتات المثال والشرح أسماء ملفات موجودة في كل سكربت.
- سكربتات `screencast` وبعض قيم `explainer-video/scripts` مأخوذة من مشاريع سابقة، ففيها أسماء لقطات وتوقيتات تخص تلك المشاريع. عدّلها لمشروعك قبل التشغيل، فهي أمثلة قابلة للتكييف وليست أدوات جاهزة لأي فيديو.
