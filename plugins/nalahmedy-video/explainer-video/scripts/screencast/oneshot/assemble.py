# Concat all chapters, master the voice, report chapter times and any silence longer than 0.6 s.
import json, subprocess, re, sys
SEG = __import__('os').environ.get('NV_EDIT_DIR','.')+'/post/seg/'
OUTD = __import__('os').environ.get('NV_EDIT_DIR','.') + '/'
ORDER = 'H C01 C02 C03 C04 C05 C06 C07 C08 C09 C10 C11 C12 C13 C14 C15 C16 C17 C18 C19 C20'.split()
TITLES = {'H': 'المقدمة', 'C01': 'الدخول لصفحة الفيوجن', 'C02': 'واجهة الفيوجن', 'C03': 'يعني إيش نود', 'C04': 'Merge أهم نود', 'C05': 'الماسك وأول نتيجة', 'C06': 'النص Text+', 'C07': 'Transform والكيفريم', 'C08': 'Spline الحركة الناعمة', 'C09': 'الألوان والتوهج', 'C10': 'تغيير السما بدون قرين سكرين', 'C11': 'التتبع ولصق النص', 'C12': 'Paint مسح الأشياء', 'C13': 'الجزيئات والغبار', 'C14': 'عالم 3D', 'C15': 'Camera Tracker', 'C16': 'Modifiers وExpressions', 'C17': 'Group وMacro', 'C18': 'جولة المكتبة', 'C19': 'المدفوع: القائمة الكاملة', 'C20': 'النتيجة النهائية'}
with open(SEG + 'list.txt', 'w') as f:
    for k in ORDER: f.write(f"file '{SEG}{k}.mp4'\n")
with open(SEG + 'alist.txt', 'w') as f:
    for k in ORDER: f.write(f"file '{SEG}{k}.wav'\n")
def r(*a): return subprocess.run(a, capture_output=True, text=True)
print(r('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', SEG + 'alist.txt', '-c:a', 'pcm_s16le', SEG + 'voice_raw.wav').stderr[-300:])
a = r('ffmpeg', '-hide_banner', '-i', SEG + 'voice_raw.wav', '-af', 'loudnorm=I=-14:TP=-2.5:LRA=11:print_format=json', '-f', 'null', '-')
m = json.loads(a.stderr[a.stderr.rindex('{'):a.stderr.rindex('}') + 1])
af = f"loudnorm=I=-14:TP=-2.5:LRA=11:measured_I={m['input_i']}:measured_LRA={m['input_lra']}:measured_TP={m['input_tp']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
print(r('ffmpeg', '-v', 'error', '-y', '-i', SEG + 'voice_raw.wav', '-af', af + ',aresample=48000', '-c:a', 'aac', '-b:a', '320k', SEG + 'voice.m4a').stderr[-300:])
out = OUTD + 'شرح_صفحة_الفيوجن_دافنشي_21.mp4'
print(r('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', SEG + 'list.txt', '-i', SEG + 'voice.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', '-shortest', out).stderr[-300:])
d = r('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out).stdout
L = r('ffmpeg', '-hide_banner', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr
print('dur', d, re.findall(r'I:\s+(-?[\d.]+) LUFS', L)[-1], re.findall(r'Peak:\s+(-?[\d.]+) dBFS', L)[-1])
s = r('ffmpeg', '-hide_banner', '-i', out, '-af', 'silencedetect=noise=-40dB:d=0.6', '-f', 'null', '-').stderr
print('silences', re.findall(r'silence_start: ([\d.]+)', s)[:20], re.findall(r'silence_duration: ([\d.]+)', s)[:20])
t = 0; ch = []
for k in ORDER:
    j = json.load(open(SEG + k + '.json'))
    ch.append(f"{int(t // 60)}:{int(t % 60):02d} {TITLES[k]}"); t += j['dur']
open(__import__('os').environ.get('NV_EDIT_DIR','.')+'/post/chapters.txt', 'w', encoding='utf8').write('\n'.join(ch))
print(len(ch), 'chapters', t)
