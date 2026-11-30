import os, glob, site
for sp in site.getsitepackages():
    for b in glob.glob(os.path.join(sp, "nvidia", "*", "bin")):
        hasattr(os, "add_dll_directory") and os.add_dll_directory(b); os.environ["PATH"] = b + os.pathsep + os.environ["PATH"]
import onnxruntime as ort, numpy as np, cv2
HOME = os.path.expanduser("~/.rembg/models")
def session(name):
    f = glob.glob(f"{HOME}/{name}/*.onnx")[0]
    s = ort.InferenceSession(f, providers=([("CUDAExecutionProvider", {"cudnn_conv_algo_search": "HEURISTIC", "arena_extend_strategy": "kSameAsRequested", "gpu_mem_limit": 13*1024**3})] if "CUDAExecutionProvider" in ort.get_available_providers() else []) + ["CPUExecutionProvider"])
    return s
def run_bire(s, rgb, size=1024):
    x = cv2.resize(rgb, (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    y = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]
    y = 1 / (1 + np.exp(-y))
    return cv2.resize(y, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR)
