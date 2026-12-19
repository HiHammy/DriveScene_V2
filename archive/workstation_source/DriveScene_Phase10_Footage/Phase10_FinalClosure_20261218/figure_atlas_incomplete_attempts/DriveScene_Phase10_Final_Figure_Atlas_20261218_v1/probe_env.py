import importlib.util,sys
print(sys.executable, {p:importlib.util.find_spec(p) is not None for p in ['pandas','matplotlib','PIL','numpy']})
