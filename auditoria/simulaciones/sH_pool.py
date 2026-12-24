"""H: el proceso de los planificadores muere (OOM, kill): ¿se recupera solo?"""
from mundo import *
import os, signal, concurrent.futures as cf
def main():
    w = Mundo(); m = mision(w); os.nice = lambda n: 0
    p = m.pool(); print('ping:', m.warm().result(40)); pid = next(iter(p._processes)); os.kill(pid, signal.SIGKILL)
    for i in range(3):
        try: print('pedido', i + 1, '->', m.warm().result(20))
        except Exception as e: print('pedido', i + 1, '->', type(e).__name__, '| es RuntimeError:', isinstance(e, RuntimeError))
if __name__ == '__main__': main()
