import os
import random
from pathlib import Path
import streamlit as st
from PIL import Image
import json

PUBLIC_ASSETS_DIR = Path("assets")
PRIVATE_ASSETS_DIR = Path("assets_private")


def get_assets_dir() -> Path:
    # 公開用があれば優先。なければ private を使う
    if PUBLIC_ASSETS_DIR.exists() and any(PUBLIC_ASSETS_DIR.iterdir()):
        return PUBLIC_ASSETS_DIR
    return PRIVATE_ASSETS_DIR


def load_display_order(assets_dir: Path) -> list[str] | None:
    order_path = assets_dir / "order.json"
    if not order_path.exists():
        return None
    try:
        data = json.loads(order_path.read_text(encoding="utf-8"))
        return [str(x) for x in data]  # 念のため str 化
    except Exception:
        # 壊れてても落とさない（必要なら st.warning にしてもOK）
        return None


def list_images():
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    assets_dir = get_assets_dir()
    if not assets_dir.exists():
        return []
    files = [
        p for p in assets_dir.iterdir()
        if p.suffix.lower() in exts and p.is_file()
    ]
    by_name = {p.name: p for p in files}

    display_order = load_display_order(assets_dir)

    # order.json が無い/空なら従来通り（名前順）
    if not display_order:
        return sorted(files, key=lambda p: p.name)

    ordered = [by_name[name] for name in display_order if name in by_name]
    order_set = set(display_order)
    rest = sorted([p for p in files if p.name not in order_set], key=lambda p: p.name)
    return ordered + rest


def init_state():
    all_imgs = [p.name for p in list_images()]
    st.session_state["all_imgs"] = all_imgs
    st.session_state["left"] = all_imgs[:]   # 初期：全部左
    st.session_state["right"] = []
    st.session_state["picked"] = []          # 直近のランダム抽選結果（表示用）


def ensure_state():
    if "left" not in st.session_state or "right" not in st.session_state or "all_imgs" not in st.session_state:
        init_state()


def move_item(name: str, src_key: str, dst_key: str):
    src = st.session_state[src_key]
    dst = st.session_state[dst_key]
    if name in src:
        src.remove(name)
        if name not in dst:
            dst.append(name)


@st.cache_data(show_spinner=False)
def load_image_bytes(assets_dir_str: str, filename: str) -> bytes:
    assets_dir = Path(assets_dir_str)
    path = assets_dir / filename
    # Pillowで開いてPNGとして返す（フォーマット差異吸収）
    img = Image.open(path).convert("RGBA")
    from io import BytesIO
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def render_column(key_list: str, move_to: str, button_prefix: str, cols_per_row: int = 3):
    names = st.session_state[key_list][:]

    if not names:
        st.info("( No picks yet. )")
        return

    assets_dir = get_assets_dir()

    tile = st.container(border=True)
    with tile:
        for i in range(0, len(names), cols_per_row):
            row = names[i : i + cols_per_row]
            cols = st.columns(cols_per_row)
            for c, name in zip(cols, row):
                with c:
                    st.image(load_image_bytes(str(assets_dir), name), use_container_width=True)
                    # 画像タップの代替：画像直下ボタン
                    label = "▶" if key_list == "left" else "↺"
                    if st.button(label, key=f"{button_prefix}_{name}", use_container_width=True):
                        move_item(name, key_list, move_to)
                        # 抽選表示は「上書き」要件があるので、手動移動時は維持（必要なら消す）
                        st.rerun()


def main():
    st.set_page_config(page_title="ARENA PICKER", layout="wide", page_icon="⚔️")
    ensure_state()

    # st.title("ARENA PICKER")

    # 上部操作パネル
    with st.container():
        spacer, c1, c2, c3 = st.columns([6, 1.8, 1.4, 1.4], vertical_alignment="bottom")

        with spacer:
            st.title("ARENA PICKER")

        with c1:
            # 左からN体ピック（初期値1）
            max_n = max(1, len(st.session_state["left"]))
            n = st.number_input("Insert a number", min_value=1, max_value=max_n, value=1, step=1, label_visibility="collapsed")

        with c2:
            if st.button("Random", use_container_width=True):
                left = st.session_state["left"]
                if len(left) == 0:
                    st.warning("( No characters left to pick. )")
                else:
                    n_int = int(n)
                    n_int = min(n_int, len(left))
                    picked = random.sample(left, k=n_int)
                    for name in picked:
                        move_item(name, "left", "right")
                    st.session_state["picked"] = picked  # 表示は上書き
                    st.rerun()

        with c3:
            if st.button("Reset", use_container_width=True):
                init_state()
                st.rerun()

    st.divider()

    # メイン：左右2コラム
    left_col, right_col = st.columns(2)

    with left_col:
        render_column("left", "right", "L", cols_per_row=13)

    with right_col:
        render_column("right", "left", "R", cols_per_row=13)

    st.divider()

    assets_dir = get_assets_dir()

    # 機能2：抽選結果を下に大きめに表示（上書き）
    picked = st.session_state.get("picked", [])
    if not picked:
        st.caption("empty")
    else:
        per_row = 13
        for i in range(0, len(picked), per_row):
            row = picked[i:i + per_row]
            missing = per_row - len(row)

            left_pad = missing // 2
            right_pad = missing - left_pad

            cols = st.columns(per_row)  # 真ん中を少し広めにする例
            k = 0
            for _ in range(left_pad):
                k += 1
            for name in row:
                with cols[k]:
                    st.image(load_image_bytes(str(assets_dir), name), caption=name, use_container_width=True)
                k += 1

if __name__ == "__main__":
    main()