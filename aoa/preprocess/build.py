"""Raw packets -> data/interim/pk.npz (phasors, true angles, labels)."""
import numpy as np
from .loader import load_raw, select_packets
from . import cfo, phasors, geometry as G


def channel_wavelength(ch):
    fc = np.where(ch <= 10, 2404 + 2 * ch, 2428 + 2 * (ch - 11)) * 1e6
    return 299792458 / fc


def build(cfg, out=None):
    df = select_packets(load_raw(cfg["paths"]["raw"]))
    return build_from_df(cfg, df, out)


def build_from_df(cfg, df, out=None):
    geo = cfg["geometry"]
    off = {int(k): v for k, v in geo["grid_offset_m"].items()}
    X = np.stack(df.iq_samples.values)
    om = cfo.estimate_omega(X)
    Q = phasors.phasors(cfo.derotate(X, om))
    ch = df.ch.values
    tx, ty = G.corrected(df.x, off), G.corrected(df.y, off)
    ax, ay = G.anchor_xy(df.ap_ip, {int(k): v for k, v in geo["anchor_grid"].items()}, off)
    az, el = G.true_angles(tx, ty, ax, ay, geo["anchor_height_m"])
    d = dict(Q=Q, lam=channel_wavelength(ch), anc=df.ap_ip.values, gx=df.x.values.astype(int), gy=df.y.values.astype(int),
             tx=tx, ty=ty, ax=ax, ay=ay, az=az, el=el, los=(df.setup_type == "LOS").values, rssi=df.rssi.values, om=om, ch=ch,
             est_raw=np.stack(df.est_raw.values), est=np.stack(df.est.values).astype(float), ts=df.timestamp.values.astype(float))
    if out:
        np.savez(out, **d)
    return d
