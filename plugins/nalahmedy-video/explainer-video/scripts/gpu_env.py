import os
try:
    import nvidia.cublas, nvidia.cudnn
    for p in (nvidia.cublas.__path__[0], nvidia.cudnn.__path__[0]):
        b = os.path.join(p, "bin"); os.add_dll_directory(b); os.environ["PATH"] = b + os.pathsep + os.environ["PATH"]
except (ImportError, AttributeError, OSError):
    pass  # no NVIDIA libraries here: the CPU is used
