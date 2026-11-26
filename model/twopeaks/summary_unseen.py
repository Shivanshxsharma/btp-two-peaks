"""Version 2 against version 1 on the same 24 splits. Run: python -m twopeaks.summary_unseen"""
import json, os, sys
import numpy as np, pandas as pd
from . import homes


NAME = sys.argv[1] if len(sys.argv) > 1 else 'unseen_v2'                        # e.g. unseen_v2_floor


def main():
    U = pd.DataFrame(json.load(open(os.path.join(homes.RES, NAME + '.json')))); n = len(U); rng = np.random.default_rng(0)
    def q(c):
        v = U[c].values; b = [np.median(rng.choice(v, n)) for _ in range(2000)]
        return '%9.1f  middle 90%% [%9.1f, %9.1f]  95%% CI of the median [%9.1f, %9.1f]  above zero %3.0f%%' % (np.median(v), np.percentile(v, 5), np.percentile(v, 95), *np.percentile(b, [2.5, 97.5]), 100 * (v > 0).mean())
    print(n, 'repeats; shares chosen: v2 AC %.2f heaters %.2f | v1 AC %.2f heaters %.2f' % (U.v2_share_ac.median(), U.v2_share_wh.median(), U.v1_share_ac.median(), U.v1_share_wh.median()))
    for c in ('v1_promise', 'v2_promise'): print('%-34s' % c, q(c))
    for who, name in (('plan', 'SAME homes, next year (2019)'), ('test', 'UNSEEN homes, next year (2019)')):
        print('---', name)
        for c in ('v1_net_second', 'v1mix_newcontrol_net_second', 'v2_net_second', 'v1_net_first', 'v2_net_first', 'v2_net20', 'v1_paid_second', 'v2_paid_second', 'v2_equip', 'v2_dem_second', 'v2_days19', 'v2_cut19', 'v2_phys19', 'v1_phys19', 'oldboth_phys19', 'both_phys19', 'oldboth_cut19'):
            print('%-34s' % (who + '_' + c), q(who + '_' + c))
        for a in ('ac', 'wh', 'both'): print('   everybody enrolled, new controller: %-5s cut19' % a, q(f'{who}_{a}_cut19'))
        print('   both beats the sum in %.0f%% of repeats; both > each alone in %.0f%%' % (100 * (U[who + '_both_cut19'] > U[who + '_ac_cut19'] + U[who + '_wh_cut19'] + .1).mean(), 100 * ((U[who + '_both_cut19'] > U[who + '_ac_cut19'] + .1) & (U[who + '_both_cut19'] > U[who + '_wh_cut19'] + .1)).mean()))
        for a in ('ac', 'wh', 'both'): print('   cut20 (winter) %-5s' % a, q(f'{who}_{a}_cut20'))
    print('best with hindsight, unseen homes', q('test_best_hindsight'))
    print('promise / delivered (same homes): v1 %.2f v2 %.2f' % (U.v1_promise.median() / U.plan_v1_net_second.median() if U.plan_v1_net_second.median() else np.nan, U.v2_promise.median() / U.plan_v2_net_second.median()))
    d = U.plan_v2_net_second - U.plan_v1_net_second; print('v2 better than v1: same homes %.0f%% (median gain %.0f); unseen homes %.0f%% (median gain %.0f)' % (100 * (d > 0).mean(), d.median(), 100 * (U.test_v2_net_second > U.test_v1_net_second).mean(), (U.test_v2_net_second - U.test_v1_net_second).median()))
    print('unseen: when the planning homes and the test homes have the same peak season? corr of delivered with base peak ratio', np.round(np.corrcoef(U.test_v2_net_second, U.test_base19 / U.plan_base19)[0, 1], 2))


if __name__ == '__main__': main()
