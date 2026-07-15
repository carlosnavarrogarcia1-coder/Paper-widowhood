import importlib.util

print("python-pptx", importlib.util.find_spec("pptx") is not None)
