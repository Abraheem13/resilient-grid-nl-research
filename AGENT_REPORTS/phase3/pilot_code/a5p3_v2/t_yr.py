import time, yr; t=time.time(); r = yr.day_run(150); print('1 day %.1f s; max dout U2 %.4f B0 %.4f' % (time.time()-t, r[1].max(), r[2].max()))
