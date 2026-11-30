# Machine settings shared by the explainer scripts. Everything can be set by environment variable.
import os, shutil, subprocess, sys

def _dir(var, *fallbacks):
    v = os.environ.get(var)
    if v:
        return os.path.abspath(v)
    if os.name == 'nt':
        for f in fallbacks:
            if os.path.isdir(f):
                return f
    return os.path.abspath('.')

WORK = _dir('NV_WORK_DIR', 'C:/nvwork')
SRC = os.path.abspath(os.environ['NV_SRC_DIR']) if os.environ.get('NV_SRC_DIR') else _dir('NV_SRC_DIR', 'C:/nvwork_src')
EDIT = _dir('NV_EDIT_DIR')

def native(*parts):
    """Path inside WORK with the system separator, as Fusion expects."""
    return os.path.normpath(os.path.join(WORK, *parts))

def _encodes(name):
    try:
        return subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=black:s=256x256', '-frames:v', '1', '-c:v', name, '-f', 'null', '-'],
                              capture_output=True, timeout=30).returncode == 0
    except Exception:
        return False

_H264 = {}
def h264(cq=19):
    """Encoder arguments: NV_H264 if set, then a hardware encoder that really works here, then libx264."""
    if 'name' not in _H264:
        forced = os.environ.get('NV_H264')
        _H264['name'] = forced or ('h264_videotoolbox' if sys.platform == 'darwin' and _encodes('h264_videotoolbox') else
                                   'h264_nvenc' if _encodes('h264_nvenc') else 'libx264')
    n = _H264['name']
    if n == 'h264_nvenc':
        return ['-c:v', n, '-preset', 'p5', '-cq', str(cq)]
    if n == 'h264_videotoolbox':
        return ['-c:v', n, '-q:v', str(max(1, min(100, 100 - 2 * int(cq))))]
    return ['-c:v', n, '-preset', 'medium', '-crf', str(cq)]

def whisper_opts():
    """faster-whisper device: CUDA only when a card is really there, otherwise the CPU."""
    try:
        import ctranslate2
        if ctranslate2.get_cuda_device_count() > 0:
            return dict(device='cuda', compute_type='float16')
    except Exception:
        pass
    return dict(device='cpu', compute_type='int8')

FONTS = {
    'mono': ['C:/Windows/Fonts/consolab.ttf', '/System/Library/Fonts/Menlo.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'],
    'bold': ['C:/Windows/Fonts/segoeuib.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'],
}
def font(kind):
    v = os.environ.get('NV_FONT')
    if v:
        return v
    for f in FONTS[kind]:
        if os.path.exists(f):
            return f
    sys.exit(f'No {kind} font found. Set NV_FONT to a font file.')
