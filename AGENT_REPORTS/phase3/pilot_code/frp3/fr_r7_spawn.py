# FR R7 check: the pilot pattern Pool(n, initializer=lambda: XC.update(XC)) with a __main__-computed global,
# under the 'spawn' start method (the only one on Windows) vs 'fork' (Linux default), plus a spawn-safe variant.
import multiprocessing as mp, os
XC = {}
def work(i): return (i, len(XC), os.environ.get('OPENBLAS_NUM_THREADS'))
def init_safe(state, env):
    os.environ.update(env); XC.update(state)            # explicit state + env pins passed to each worker
if __name__ == '__main__':
    XC.update({'bank': list(range(5))})
    for meth in ('fork', 'spawn'):
        try:
            with mp.get_context(meth).Pool(2, initializer=lambda: XC.update(XC)) as p: print(meth, 'pilot pattern ->', p.map(work, range(2)))
        except Exception as e: print(meth, 'pilot pattern -> FAILS:', type(e).__name__, str(e)[:90])
    with mp.get_context('spawn').Pool(2, initializer=init_safe, initargs=(dict(XC), {'OPENBLAS_NUM_THREADS': '1'})) as p:
        print('spawn, explicit initargs ->', p.map(work, range(2)))
