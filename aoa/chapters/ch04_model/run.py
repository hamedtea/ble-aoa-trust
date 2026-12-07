def run(cfg):
    return {}


def figures(cfg):
    from aoa.viz.text_tables import symbol_table
    symbol_table(cfg, 4, "table04_symbols")
    print("ch04: Table 4 written; Table 5, Table 6 and Figure 9 need the estimators and are produced by ch05_estimators (python main.py figures --chapters ch05_estimators)")
