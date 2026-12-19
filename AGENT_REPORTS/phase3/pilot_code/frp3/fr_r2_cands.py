# FR R2: which SimBench candidate feeders could host topology families at all (open switches = tie candidates)?
import warnings; warnings.filterwarnings('ignore')
import simbench as sb, numpy as np
codes = ['1-MV-rural--0-sw', '1-MV-semiurb--0-sw', '1-MV-urban--0-sw', '1-MV-comm--0-sw',
         '1-LV-rural1--0-sw', '1-LV-rural2--0-sw', '1-LV-rural3--0-sw', '1-LV-semiurb4--0-sw', '1-LV-semiurb5--0-sw', '1-LV-urban6--0-sw']
for c in codes:
    try:
        net = sb.get_simbench_net(c)
        sw = net.switch; open_ls = int(((sw.et == 'l') & (~sw.closed)).sum()); open_bb = int(((sw.et == 'b') & (~sw.closed)).sum())
        pv = net.sgen[net.sgen.type.astype(str).str.contains('PV|RES', case=False, regex=True)].p_mw.sum()
        print('%-22s buses %4d lines %4d open line-switches %3d open bus-switches %3d | PV-type sgen %.2f MW | load %.2f MW' % (
            c, len(net.bus), len(net.line), open_ls, open_bb, pv, net.load.p_mw.sum()))
    except Exception as e:
        print(c, 'ERR', type(e).__name__, str(e)[:80])
