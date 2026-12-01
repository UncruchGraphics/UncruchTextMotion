# -*- coding: utf-8 -*-
"""
Uncruch Text Motion - ComfyUI custom node (v1.8.1)

v1.7.1 (2026-11-27): 強さの並び順を「普通／弱い／強い」に変更し、
新規ノードの初期値が「普通」（＝設計値）になるようにした。
プルダウンの初期値は先頭の項目になるため（フォント一覧で Regular を
先頭にしたのと同じ理由）。動き自体は v1.7 から変更なし。

v1.7.2 (2026-11-27): 実機テストで、全パターンでフェードイン（徐々に濃くなる）が
効かず、1フレーム目から文字がベタッと出る問題を確認。本人の環境の画像ライブラリが
「塗りの色に付けた透明度」を文字描画で無視する挙動と切り分け、透明度は塗りに頼らず、
1文字ずつ別レイヤーに不透明で描いてから透明度チャンネルへ直接掛ける方式に変更した。
影の透明度も同じ方式。動きの計算は v1.7 から変更なし。

v1.7.3 (2026-11-28): 「文字だけ」出力を、透明なレイヤー（RGBA）から
「黒背景に合成した画像」に変更。理由：実機テストの動画はすべて「文字だけ」出力から
作られていたが、動画にすると透明度（アルファ）が捨てられ、白い文字の形だけが残るため、
フェードインが見えず、0フレーム目にも文字が出て見えた（ノードの計算自体は正常だった。
画素数850個が一致することで確定）。黒背景に合成しておけば、動画にしてもフェードが
そのまま見える。AE等で使う場合はスクリーン合成やルミナンスマットとして使える。
なお v1.7.2 で行った「透明度を透明度チャンネルへ直接掛ける」描き方は、
環境に依存しない確実な方法としてそのまま残す。

v1.7.4 (2026-11-28): 「文字だけ」出力を透明（RGBA）に戻した（本人の絶対条件）。
v1.7.3 の黒背景合成は取りやめ。背景が透明でなければ、利用者が自分の映像へ
合成する用途に使えないため。注意：mp4等の動画形式は透明を保持できないので、
「文字だけ」出力を動画にすると透明度は落ちて見える。フェードの確認は
「合成済み」出力で行い、透明のまま取り出す時はPNG連番で書き出すこと。

v1.8 (2026-11-28): 色指定に「色見本」プルダウンを追加（第5週の色指定の仕上げ）。
文字の色は、見本（白・黒・グレー・赤・オレンジ・黄・緑・水色・青・ピンク）から
選ぶか、「自分で指定（下の色コード）」で従来の16進数コードを使う。
カラーピッカーはJSが要るため、JSなしでできるこの形にした（仕様書4.2項の
「よく使う色の見本集」の考え方）。影と縁取りの色は16進数コードのまま。
入力が増えたため、v1.7.x のワークフローは新規ノードで組み直すこと。

v1.9 (2026-11-29): 表示と選択肢の値を英語へ統一（無料版を英語表示で出すため）。
・項目のキー名：色見本→color_preset、自分で指定用コード→color。
  ノード名「Text Motion 合成」→「Text Motion Composite」、
  出力名「合成済み」「文字だけ」→「Composited」「Text Only」。
・選択肢の値：動き「POP-IN（下から）」→「POP-IN (from below)」など10項目、
  強さ「普通／弱い／強い」→「Normal／Weak／Strong」、
  色見本「白 #FFFFFF」→「White #FFFFFF」など、「自分で指定（下の色コード）」→
  「Custom (use code below)」。
・動き・値・並びは v1.8.1 と同じ。保存済みワークフローの日本語の値も
  そのまま使える（読み替え表で英語へ変換する）。新規の初期値は英語の先頭項目。

v1.10 (2026-11-29): 出力に「Preview」を追加（第5週の仕上げ）。
文字レイヤーを中間の灰色（#808080）の背景へ合成した、動き確認専用の出力。
白文字でも黒文字でも、フェードの薄さまで目で確認できるようにするため。
「Text Only」は透明（RGBA）のまま変えていない（本人の絶対条件）。
Preview は確認用で、製品の合成には使わない。既存ワークフローの
Composited／Text Only の線はそのまま使える（出力は末尾への追加のみ）。

v1.10.3 (2026-11-30): メモリの使い方を直した（第6週の第三者確認で見つかった問題）。
動画全体を float32 のまま 255 倍してから uint8 へ変換していたため、入力と
同じ大きさのコピーが2つでき、22秒・FullHD（628フレーム）の動画で 14.6GiB の
確保に失敗した。変換を1フレーム単位にし、出力も uint8 で溜めてから最後に
float32 へ変換するようにした。描画結果は変わらない（画素単位で一致を確認）。
ただし動画そのものと出力3系統分の大きさは変わらないため、メモリ 16GB の
PC で 22秒・FullHD を通すにはまだ足りない。長い動画への根本対策は別途検討する。
その間の対策として、実行前にメモリの概算チェックを入れ、無理な大きさの
動画は処理を始める前に、分かる言葉のエラーで止めるようにした
（本人の判断で、軽い対策を先に採ることになった）。

v1.10.2 (2026-11-29): 色コード欄の表示名を「color」から「custom_color」へ変更。
色見本の選択肢が「Custom (use code below)」（下のコードを使って）と案内するのに、
下の欄の名前がただの color では役割が伝わらない（本人の指摘）。
変えたのは欄の名前だけで、動き・描画・値は v1.10.1 と同じ。
保存済みワークフローは値の並び順で読み込まれるため、そのまま使える。

v1.10.1 (2026-11-29): 文字の初期値を「こんにちは」から「HELLO」へ変更。
英語版へ移行したため、初めてノードを置いた時に見える文字も英語に揃える。
変えたのは初期値だけで、動き・描画は v1.10 と同じ。第6週の検証の前に
入れる（検証は、出荷する物そのもので行うため）。

無料版 (2026-11-30): v1.10.3 を土台に、動きを POP-IN の4方向だけへ絞った無料配布用の版。
動き・描画・出力（Composited／Text Only／Preview）は v1.10.3 と同じで、
違うのは MOTION_OPTIONS の中身と parse_motion の扱いだけ。RISE-IN／TRACK-IN は有料版に入る。
第6週の第三者確認（別PCでのダウンロードからのシミュレーション）で使う。

v1.8.1 (2026-11-29): 色の欄の表示名を変更（本人の指摘への対策）。
色見本で色を選んでも、下に color の欄と値（#FFFFFF）が残って見え、
「どちらが効いているのか」と混乱させるため、表示名を役割が分かる形にした。
・「color_preset」→「色見本」
・「color」→「自分で指定用コード」（色見本で「自分で指定」を選んだ時だけ有効）
並びと値は変えていないため、v1.8 のワークフローはそのまま読み込める。
欄そのものを隠す・無効にする対策はJSが要るため、JS可否の判定後に改めて検討する。

v1.7 (2026-11-27): 入力の形を「決め打ち＋強さ」へ作り替えた（本人の発案・決定）。
・「pattern」「direction」の2つのプルダウンを廃止し、「motion」1つに統合。
  項目は動きと向きの組み合わせ10通り（POP-IN／RISE-IN は上下左右の4通り、
  TRACK-IN は右から／左からの2通りのみ＝上から・下からの項目自体が無い）。
・遅れ・長さ・距離・行き過ぎ・全体の跳ねのつまみを廃止し、設計値で固定。
  代わりに「strength（強さ）」プルダウン（弱い／普通／強い）を追加し、
  強さに応じて距離だけを切り替える（パターンごとの対応表 STRENGTH_DISTANCE）。
・これにより v1.6 の「パターンの標準設定を使う」切り替えも不要になり廃止。
  画面側の仕掛け（JS）は v1.6 に続き使わない（Python 本体だけで完結）。

v1.6 (2026-11-27): 画面側（JS拡張）の仕組みをやめ、本体側へ切り替えた。
診断版 v1.5.3 の緑の札が出ず、画面側プログラムが実機で実行されないことが
確定したため（サーバーはJSファイルを配れているのに、画面が読み込まない）。
新しく「パターンの標準設定を使う」つまみ（初期値ON）を追加。ONの間は、
遅れ・長さ・距離・全体の跳ねを、選んだパターンの標準値で生成する。
OFFにすれば従来どおり、つまみの値がそのまま使われる。
向きは従来どおりつまみで選ぶ（TRACK-INで上から／下からを選んでも、
本体側で右から扱いにする保険は残してある）。web フォルダは不要になった。
カラーピッカー化（第5週予定）は画面側の仕掛けが要るため見送り。
代わりに「よく使う色のプルダウン＋16進数入力」の併用を検討する。

v1.5.2 (2026-11-27): JS拡張の新旧両対応。v1.5.1 でも実機で効かなかったため、
JS側の書き方を変えた（callback＋valueChange の2経路、setValue／setOption優先、
ノードの見分けを comfyClass ではなく pattern つまみの内容で行う）。
Python側の動きは v1.5.1 から変更なし。

v1.5.1 (2026-11-27): 向きの出し分けが実機で効かなかった問題の修正。
JS側に nodeCreated／loadedGraphNode フックを追加し、保存済みワークフローから
開いたノードにも出し分けが働くようにした。Python側の動きは v1.5 から変更なし。

v1.5 (2026-11-27): TRACK-IN 選択時は「向き」から「上から／下から」を外して
選べなくした（web/js 側の出し分け。ComfyUIのプルダウンには項目ごとの
グレー表示がないため、項目そのものを出し分ける方式）。Python側の動きは v1.4 と同じで、
万一「TRACK-IN＋上から」が送られてきた場合も「右から」として扱う保険は残してある。

v1.4 (2026-11-27): 実機検証（本人の指摘）を受けて TRACK-IN の動きを作り直した。
・TRACK-IN では「上から／下から」は効かないため、向きに「右から／左から」を追加
  （POP-IN／RISE-IN でも横から入る動きとして使える）。
・TRACK-IN の開始位置は align（左寄せ／中央／右寄せ）の端を固定しない。
  右から＝全文字が最終位置より右に（右へ行くほど大きく）ずれて始まり、
  左から＝全文字が左にずれて始まる。字間の広がりは従来どおり
  「開始位置の距離」×間隔数ぶん。このため align が left でも最初の文字が、
  right でも最後の文字が、center でも向きの側から全文字がスライドする。

v1.3 (2026-11-27): TM-03 TRACK-IN を追加（字間が広い状態から1文字ずつ詰まって止まる。
「開始位置の距離」つまみ＝字間を広げる量として使う）。

v1.2 (2026-11-27): パターン切替を追加（POP-IN／RISE-IN。プリセットJSONで切替）。
「入ってくる向き（下から／上から）」の切替つまみを追加（B案、本人の決定。
DROP-INを独立パターンにはしない）。全体の跳ねを「画像の拡大・縮小」から
「倍率に合わせて描き直す」方式へ変更し、跳ねの間に文字の縁が汚くなる問題
（仕様書4.7項）を直した。font_path_override はフォント選択のすぐ下へ戻した。

文字をプログラムで描画し、1文字単位の動きを付けて映像へ合成するノード。
映像生成モデルには文字を描かせない（打ち替え可能・日本語対応のため）。

設計の正本は試作仕様書（text-motion-prototype-01-spec.md）。
POP-IN の数値は AE 見本（2026-11-26確定）に基づく。

This code is written from scratch. No code from other text-overlay nodes
(including GPL-licensed ones) is used.
"""

import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

try:
    import torch
except Exception:  # ComfyUI の外（単体テスト）でも描画関数を使えるように
    torch = None

NODE_DIR = os.path.dirname(os.path.abspath(__file__))
FONTS_DIR = os.path.join(NODE_DIR, "fonts")
PRESETS_DIR = os.path.join(NODE_DIR, "presets")

_font_cache = {}


# ---------------------------------------------------------------- preset

_FALLBACK_PRESET = {
    "preset_name": "POP-IN",
    "easing": "easeOutBack",
    "overshoot_s": 1.70158,
    "direction": 1,
    "alpha_mode": "linear",
    "delay_frames": 6,
    "duration_frames": 12,
    "start_distance": 100,
    "bounce": {"enabled_default": True, "amp_percent": 5,
               "duration_frames": 12, "waves": 3, "decay": 1.5},
}

# ノードのパターン一覧に出す順番（ファイル名 → 表示名）
_PATTERN_FILES = [
    ("pop_in.json", "POP-IN"),
    ("rise_in.json", "RISE-IN"),
    ("track_in.json", "TRACK-IN"),
    ("drop_in.json", "DROP-IN"),
]
# v1.2で一覧に出すパターン（DROP-INの出し方は A／B の決定後に反映する）
_PATTERN_ENABLED = ["POP-IN", "RISE-IN", "TRACK-IN"]


def load_presets():
    """presets フォルダの全プリセットを {表示名: 内容} で返す。"""
    presets = {}
    if os.path.isdir(PRESETS_DIR):
        for fname, _disp in _PATTERN_FILES:
            path = os.path.join(PRESETS_DIR, fname)
            if not os.path.isfile(path):
                continue
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                name = data.get("preset_name", fname)
                presets[name] = data
            except Exception:
                continue
    if "POP-IN" not in presets:
        presets["POP-IN"] = dict(_FALLBACK_PRESET)
    return presets


_PRESETS = load_presets()
PATTERN_NAMES = [n for n in _PATTERN_ENABLED if n in _PRESETS] or ["POP-IN"]


def load_preset(name="POP-IN"):
    return _PRESETS.get(name, _PRESETS.get("POP-IN", dict(_FALLBACK_PRESET)))


def effective_values(preset, use_preset_defaults,
                     delay_frames, duration_frames, start_distance, bounce):
    """生成に使う遅れ・長さ・距離・跳ねを決める。

    v1.6 までの仕組み（標準設定を使うON/OFF）。v1.7 では入力自体を
    決め打ちにしたため apply() からは使わないが、過去版の検証用に残す。"""
    if use_preset_defaults:
        return (
            int(preset.get("delay_frames", delay_frames)),
            int(preset.get("duration_frames", duration_frames)),
            int(preset.get("start_distance", start_distance)),
            bool(preset.get("bounce", {}).get("enabled_default", bounce)),
        )
    return delay_frames, duration_frames, start_distance, bounce


# ---------------------------------------------------------------- v1.7 motion / strength

# 「動き」プルダウンの項目：動きと向きの組み合わせ（全10通り）。
# TRACK-IN は横の動き専用なので、上から・下からの項目自体を用意しない
# （本人の依頼：TRACK-IN の上から・下からを消す、を項目の有無で実現する）。
MOTION_OPTIONS = [
    "POP-IN (from below)", "POP-IN (from above)", "POP-IN (from right)", "POP-IN (from left)",
]

# v1.8.1 までの日本語の項目名 → 英語への読み替え表。
# 保存済みワークフローの日本語の値も、そのまま使えるようにする。
_MOTION_ALIASES = {
    "POP-IN（下から）": "POP-IN (from below)", "POP-IN（上から）": "POP-IN (from above)",
    "POP-IN（右から）": "POP-IN (from right)", "POP-IN（左から）": "POP-IN (from left)",
    "RISE-IN（下から）": "RISE-IN (from below)", "RISE-IN（上から）": "RISE-IN (from above)",
    "RISE-IN（右から）": "RISE-IN (from right)", "RISE-IN（左から）": "RISE-IN (from left)",
    "TRACK-IN（右から）": "TRACK-IN (from right)", "TRACK-IN（左から）": "TRACK-IN (from left)",
}

_DIRECTIONS = ["from below", "from above", "from right", "from left"]


def parse_motion(label):
    """「POP-IN (from below)」のような項目名を (パターン名, 向き) に分ける。

    日本語の古い項目名が来た場合は、読み替え表で英語へ直してから分ける。
    分けられない文字列が来た場合は ("POP-IN", "from below") として扱う。
    無料版では、パターンは常に "POP-IN" を返す（向きだけを引き継ぐ）。
    画面の選択肢に無い RISE-IN／TRACK-IN の名前が来ても POP-IN になる。"""
    label = _MOTION_ALIASES.get(label, label)
    for pattern in ("POP-IN", "RISE-IN", "TRACK-IN"):
        if label.startswith(pattern):
            for d in _DIRECTIONS:
                if d in label:
                    return "POP-IN", d
            return "POP-IN", "from below"
    return "POP-IN", "from below"


STRENGTH_NAMES = ["Normal", "Weak", "Strong"]

# v1.8.1 までの日本語の強さ → 英語への読み替え表。
_STRENGTH_ALIASES = {"弱い": "Weak", "普通": "Normal", "強い": "Strong"}

# 強さごとの距離（px）。「普通」が設計値（プリセットの start_distance と一致）。
# 2026-11-27 の相談で決めた値。表に無いパターン（将来追加分）は
# 設計値 × 0.6／1.0／1.4（切り捨て／四捨五入）で代用する。
STRENGTH_DISTANCE = {
    "POP-IN": {"Weak": 60, "Normal": 100, "Strong": 140},
    "RISE-IN": {"Weak": 25, "Normal": 40, "Strong": 60},
    "TRACK-IN": {"Weak": 40, "Normal": 60, "Strong": 85},
}
_STRENGTH_FALLBACK_FACTOR = {"Weak": 0.6, "Normal": 1.0, "Strong": 1.4}


def strength_distance(pattern, strength, preset):
    """強さから、そのパターンの距離（px）を決める。"""
    strength = _STRENGTH_ALIASES.get(strength, strength)
    table = STRENGTH_DISTANCE.get(pattern)
    if table is not None and strength in table:
        return int(table[strength])
    base = int(preset.get("start_distance", 100))
    factor = _STRENGTH_FALLBACK_FACTOR.get(strength, 1.0)
    return int(round(base * factor))


# ---------------------------------------------------------------- fonts

def list_fonts():
    """フォント一覧を作る。同梱フォントを先頭に、続いてPCのフォントを出す。

    2026-11-27の本人の訂正で、PCフォントの一覧は v1 と同じく残すことにした。
    PCフォントは利用者のPCにあるファイルを読むだけで、私たちがフォントを
    配布するわけではないため、著作権上の問題はない（ライセンス確認は
    利用者自身の責任。同梱フォントだけが商用・再配布の確認済み）。
    同梱分の表示名は「書体名＋太さ」にし、初期選択は Regular。
    それでも一覧に出ないフォントは font_path_override（任意項目）で指定する。"""
    # 並び順は Regular を先頭に（新規ノードの初期選択が Regular になるように）
    display = [
        ("NotoSansCJKjp-Regular.otf", "Noto Sans CJK JP Regular"),
        ("NotoSansCJKjp-Thin.otf", "Noto Sans CJK JP Thin"),
        ("NotoSansCJKjp-Black.otf", "Noto Sans CJK JP Black"),
    ]
    found = {}
    if os.path.isdir(FONTS_DIR):
        for fname, label in display:
            path = os.path.join(FONTS_DIR, fname)
            if os.path.isfile(path):
                found[label] = path
    # PCのフォント（Windows全体＋ユーザー個人のインストール先）
    font_dirs = [r"C:\Windows\Fonts"]
    local_app = os.environ.get("LOCALAPPDATA")
    if local_app:
        font_dirs.append(os.path.join(local_app, "Microsoft", "Windows", "Fonts"))
    for d in font_dirs:
        if os.path.isdir(d):
            for name in sorted(os.listdir(d)):
                if name.lower().endswith((".ttf", ".otf")):
                    found.setdefault("Win: " + name, os.path.join(d, name))
    if not found:
        found["(フォント未検出)"] = ""
    return found


_FONT_MAP = list_fonts()


def get_font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


# ---------------------------------------------------------------- motion math

def ease_out_back(t, s):
    """AE見本で確定した easeOutBack。t=0.5, s=1.70158 で約1.088（行き過ぎ約10%）。"""
    u = t - 1.0
    return 1.0 + (s + 1.0) * u * u * u + s * u * u


def ease_out_cubic(t):
    """速く出て、なめらかに止まる（行き過ぎなし）。RISE-IN用。"""
    return 1.0 - (1.0 - t) ** 3


def char_progress(frame, index, start_frame, delay, duration,
                  preset, overshoot_mult=1.0):
    """1文字ぶんの (進み具合 progress, alpha 0..1) を返す。まだ出番でなければ None。

    プリセットの easing（緩急）／alpha_mode（linear=等速、progress=緩急に連動）に従う。"""
    local = frame - (start_frame + index * delay)
    if local < 0:
        return None
    t = min(local / float(duration), 1.0)
    if preset.get("easing") == "easeOutCubic":
        progress = ease_out_cubic(t)
    else:
        s = preset.get("overshoot_s", 1.70158) * overshoot_mult
        progress = ease_out_back(t, s)
    if preset.get("alpha_mode") == "progress":
        alpha = max(0.0, min(progress, 1.0))
    else:
        alpha = t
    return progress, alpha


def char_state(frame, index, start_frame, delay, duration, distance,
               preset, overshoot_mult=1.0):
    """直線の動き用：1文字ぶんの (x_offset_px, y_offset_px, alpha) を返す。

    向きは preset の axis（"y"=縦／"x"=横）と sign（+1=下から・右から／-1=上から・左から）
    で決まる。縦の時は従来どおり y だけが動き、横の時は x だけが動く。"""
    pa = char_progress(frame, index, start_frame, delay, duration,
                       preset, overshoot_mult)
    if pa is None:
        return None
    progress, alpha = pa
    sign = preset.get("sign", preset.get("direction", 1))
    off = sign * (1.0 - progress) * distance
    if preset.get("axis", "y") == "x":
        return off, 0.0, alpha
    return 0.0, off, alpha


def track_displacement(index, n_chars, distance, direction_name):
    """TRACK-IN用：その文字の開始位置が最終位置からどれだけ横にずれるか（px）。

    右から：右へ行く文字ほど大きく右にずれる（+distance×(index+1)）。
    左から：左へ行く文字ほど大きく左にずれる（-distance×(n_chars-index)）。
    どちらの場合も、隣り合う文字の間隔は最終形より distance ぶん広くなり、
    かつ端の文字（最初の文字・最後の文字）も必ずずれる（align に依らない）。
    上から／下からが選ばれている時は「右から」として扱う（TRACK-INは横の動き）。
    なお出現の順番は、右から＝左の文字から／左から＝右の文字から（render側で制御）。
    逆にすると途中で文字同士が重なるため（数値シミュレーションで確認済み）。"""
    if direction_name == "左から":
        return -distance * (n_chars - index)
    return distance * (index + 1)


def bounce_scale(frame, start_frame, n_chars, delay, duration, preset_bounce):
    """全体の跳ね（バウンド型）。最後の文字が着地した後から始まる。"""
    last_end = start_frame + (n_chars - 1) * delay + duration
    bd = preset_bounce.get("duration_frames", 12)
    p = (frame - last_end) / float(bd)
    if p < 0.0 or p >= 1.0:
        return 1.0
    amp = preset_bounce.get("amp_percent", 5) / 100.0
    waves = preset_bounce.get("waves", 3)
    decay = preset_bounce.get("decay", 1.5)
    return 1.0 + amp * math.sin(p * math.pi * waves) * math.pow(1.0 - p, decay)


# ---------------------------------------------------------------- drawing

def parse_color(text, fallback=(255, 255, 255)):
    try:
        h = text.strip().lstrip("#")
        if len(h) == 6:
            return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except Exception:
        pass
    return fallback


# 色見本（v1.8）：よく使う色をプルダウンから選べるようにする。
# 「自分で指定（下の色コード）」を選んだ時だけ、16進数コードの欄を使う。
COLOR_PRESET_HEX = {
    "White #FFFFFF": "#FFFFFF",
    "Black #000000": "#000000",
    "Gray #808080": "#808080",
    "Red #FF0000": "#FF0000",
    "Orange #FF8000": "#FF8000",
    "Yellow #FFFF00": "#FFFF00",
    "Green #00B050": "#00B050",
    "Light Blue #00B0F0": "#00B0F0",
    "Blue #0070FF": "#0070FF",
    "Pink #FF66B4": "#FF66B4",
}
COLOR_CUSTOM_LABEL = "Custom (use code below)"
# v1.8.1 までの日本語の色見本 → 英語への読み替え表。
_COLOR_ALIASES = {
    "白 #FFFFFF": "White #FFFFFF", "黒 #000000": "Black #000000",
    "グレー #808080": "Gray #808080", "赤 #FF0000": "Red #FF0000",
    "オレンジ #FF8000": "Orange #FF8000", "黄 #FFFF00": "Yellow #FFFF00",
    "緑 #00B050": "Green #00B050", "水色 #00B0F0": "Light Blue #00B0F0",
    "青 #0070FF": "Blue #0070FF", "ピンク #FF66B4": "Pink #FF66B4",
    "自分で指定（下の色コード）": "Custom (use code below)",
}
COLOR_PRESET_NAMES = list(COLOR_PRESET_HEX.keys()) + [COLOR_CUSTOM_LABEL]


def resolve_color(preset_name, hex_text, fallback=(255, 255, 255)):
    """色見本の選択と16進数コードから、実際に使う色を決める。"""
    preset_name = _COLOR_ALIASES.get(preset_name, preset_name)
    if preset_name in COLOR_PRESET_HEX:
        return parse_color(COLOR_PRESET_HEX[preset_name], fallback)
    return parse_color(hex_text, fallback)


def render_text_layer(width, height, frame, text, font_path, font_size,
                      color_rgb, pos_x_ratio, pos_y_ratio, align,
                      letter_spacing, start_frame, delay, duration,
                      distance, overshoot_mult, preset,
                      bounce_on, shadow_on, shadow_rgb, shadow_opacity,
                      shadow_angle, shadow_distance, shadow_blur,
                      outline_width, outline_rgb, direction_name="from below"):
    """そのフレームの文字レイヤー（透明RGBA）を描く。"""
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    if not text:
        return layer
    chars = list(text)
    anchor_x = pos_x_ratio * width
    anchor_y = pos_y_ratio * height

    # 全体の跳ね（v1.2〜）：描き終わった画像を拡大・縮小するのではなく、
    # 倍率に合わせてフォントサイズと配置を変えて描き直す。
    # 画像の引き伸ばしだと縁の半透明ピクセルが再計算されて汚くなるため（仕様書4.7項）。
    # 跳ねは全文字が着地した後だけに起きるので、この描き直しで見た目は同じになる。
    scale = 1.0
    if bounce_on:
        scale = bounce_scale(frame, start_frame, len(chars), delay, duration,
                             preset.get("bounce", {}))
    eff_font_size = max(1, int(round(font_size * scale)))
    font = get_font(font_path, eff_font_size)
    probe = ImageDraw.Draw(layer)
    advances = [probe.textlength(ch, font=font) for ch in chars]
    spacing_eff = letter_spacing * scale
    total_w = sum(advances) + spacing_eff * (len(chars) - 1)
    if align == "center":
        start_x = anchor_x - total_w / 2.0
    elif align == "right":
        start_x = anchor_x - total_w
    else:
        start_x = anchor_x
    outline_eff = int(round(outline_width * scale))

    # 影は別レイヤーに描いてぼかしてから下に敷く
    shadow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0)) if shadow_on else None

    # v1.7.2：透明度は「塗りの色に付けた透明度」に頼らない。
    # 環境（画像ライブラリの版）によっては文字描画で塗りの透明度が無視され、
    # フェードインが効かず1フレーム目からベタッと出てしまうため。
    # 1文字ずつ別レイヤーに不透明で描き、透明度チャンネルへ直接掛けてから重ねる。

    # 影のずらし量：方向（角度）と距離から計算する。
    # 角度は時計回りで 0度=右、90度=下、180度=左、270度=上。初期値45度＝右下。
    rad = math.radians(shadow_angle)
    sh_dx = shadow_distance * scale * math.cos(rad)
    sh_dy = shadow_distance * scale * math.sin(rad)

    # TRACK-IN用：最終配置の中心位置だけを先に決める（v1.4で作り直し）。
    # 開始位置は align の端を固定せず、向き（右から／左から）に応じて
    # 全文字を同じ側へずらす。ずらし量は track_displacement() を参照。
    # 「開始位置の距離」つまみ＝字間を広げる量（1つの間隔あたりのpx）は従来どおり。
    track_mode = preset.get("motion") == "track"
    final_cxs = []
    if track_mode:
        fx = start_x
        for i in range(len(chars)):
            final_cxs.append(fx + advances[i] / 2.0)
            fx += advances[i] + spacing_eff

    x = start_x
    for i, ch in enumerate(chars):
        if track_mode:
            # 出現順：右から＝左の文字から／左から＝右の文字から。
            # 左からで左→右順にすると、先に出た左端の文字へ後続が追いついて重なる。
            order_i = (len(chars) - 1 - i) if direction_name == "from left" else i
            pa = char_progress(frame, order_i, start_frame, delay, duration,
                               preset, overshoot_mult)
            x += advances[i] + spacing_eff
            if pa is None:
                continue
            progress, alpha = pa
            disp = track_displacement(i, len(chars), distance,
                                      direction_name) * scale
            cx = final_cxs[i] + disp * (1.0 - progress)
            x_off = 0.0
            y_off = 0.0
        else:
            state = char_state(frame, i, start_frame, delay, duration, distance,
                               preset, overshoot_mult)
            cx = x + advances[i] / 2.0
            x += advances[i] + spacing_eff
            if state is None:
                continue
            x_off, y_off, alpha = state
            cx += x_off
        a = int(round(255 * alpha))
        cy = anchor_y + y_off
        if shadow_on:
            sh_a = int(round(a * shadow_opacity / 100.0))
            tmp_sh = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            ImageDraw.Draw(tmp_sh).text(
                (cx + sh_dx, cy + sh_dy), ch, font=font,
                fill=shadow_rgb + (255,), anchor="mm",
                stroke_width=outline_eff)
            if sh_a < 255:
                lut = [v * sh_a // 255 for v in range(256)]
                tmp_sh.putalpha(tmp_sh.getchannel("A").point(lut))
            shadow_layer = Image.alpha_composite(shadow_layer, tmp_sh)
        tmp = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text(
            (cx, cy), ch, font=font,
            fill=color_rgb + (255,), anchor="mm",
            stroke_width=outline_eff,
            stroke_fill=outline_rgb + (255,) if outline_eff > 0 else None)
        if a < 255:
            lut = [v * a // 255 for v in range(256)]
            tmp.putalpha(tmp.getchannel("A").point(lut))
        layer = Image.alpha_composite(layer, tmp)

    if shadow_on:
        if shadow_blur > 0:
            shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(shadow_blur))
        out = Image.alpha_composite(shadow_layer, layer)
    else:
        out = layer
    return out


# ---------------------------------------------------------------- node

def _available_memory_bytes():
    """今使えるメモリの量（バイト数）。取得できない環境では None を返す。

    psutil（ComfyUI が使っているライブラリ）があればそれを使い、
    無ければ Windows の API、それも無ければ OS の情報から取る。
    どれも取れない場合は None（チェックをしない）にする。
    利用者の実行を、こちらの都合で止めないため。
    """
    try:
        import psutil
        return int(psutil.virtual_memory().available)
    except Exception:
        pass
    try:
        import ctypes

        class _MemoryStatusEx(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        status = _MemoryStatusEx()
        status.dwLength = ctypes.sizeof(_MemoryStatusEx)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return int(status.ullAvailPageFile)
    except Exception:
        pass
    try:
        return int(os.sysconf("SC_PAGE_SIZE")) * int(os.sysconf("SC_AVPHYS_PAGES"))
    except Exception:
        return None


def _memory_error_message(frames, height, width, available_bytes):
    """動画が大きすぎる場合のエラー文。問題なければ None。

    必要量の概算は、入力（float32）1つ分 ×5。
    入力そのものに加えて、出力3系統と変換中の置き場所が要るため。
    概算が今使えるメモリを超えるなら、処理を始める前に止める。
    途中でメモリ不足の英語エラーになるより、その方が利用者に伝わる。
    """
    if available_bytes is None:
        return None
    estimate = int(frames) * int(height) * int(width) * 3 * 4 * 5
    if estimate <= available_bytes:
        return None
    return (
        "TextMotion: this video is too large for the available memory "
        f"({frames} frames, {width} x {height}). "
        f"It needs about {estimate / (1024 ** 3):.1f} GB, "
        f"but only about {available_bytes / (1024 ** 3):.1f} GB is available. "
        "Please use a shorter clip or a lower resolution."
    )


class TextMotionComposite:
    """映像フレーム列に、文字モーションを合成するノード。"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "text": ("STRING", {"default": "HELLO", "multiline": False}),
                # v1.7：動きと向きを1つのプルダウンに統合（全10通り）。
                # TRACK-IN には上から・下からの項目自体が無い。
                "motion": (MOTION_OPTIONS,),
                # v1.7：強さで距離だけを切り替える（弱い／普通／強い）。
                # 遅れ・長さ・跳ねはパターンの設計値で固定（つまみ無し）。
                "strength": (STRENGTH_NAMES,),
                "font": (list(_FONT_MAP.keys()),),
                # 普段は空欄の予備機能。自分のフォントファイルを使いたい時だけ、
                # フォントファイルの場所（例：C:\Fonts\MyFont.ttf）を直接書く。
                # 入っている場合は、一覧で選んだフォントよりこちらが優先される。
                # 置き場所はフォント選択のすぐ下（2026-11-27、本人の判断で v1 と同じ位置）。
                "font_path_override": ("STRING", {"default": "", "multiline": False}),
                "font_size": ("INT", {"default": 80, "min": 8, "max": 600, "step": 1}),
                "color_preset": (COLOR_PRESET_NAMES,),
                "custom_color": ("STRING", {"default": "#FFFFFF", "multiline": False}),
                "position_x": ("FLOAT", {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.01}),
                "position_y": ("FLOAT", {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.01}),
                "align": (["center", "left", "right"],),
                "letter_spacing": ("INT", {"default": 0, "min": -20, "max": 300, "step": 1}),
                "start_frame": ("INT", {"default": 0, "min": 0, "max": 100000, "step": 1}),
                "shadow": ("BOOLEAN", {"default": False}),
                "shadow_color": ("STRING", {"default": "#000000", "multiline": False}),
                "shadow_opacity": ("INT", {"default": 60, "min": 0, "max": 100, "step": 1}),
                "shadow_angle": ("INT", {"default": 45, "min": 0, "max": 360, "step": 1}),
                "shadow_distance": ("INT", {"default": 6, "min": 0, "max": 40, "step": 1}),
                "shadow_blur": ("INT", {"default": 3, "min": 0, "max": 20, "step": 1}),
                "outline_width": ("INT", {"default": 0, "min": 0, "max": 20, "step": 1}),
                "outline_color": ("STRING", {"default": "#000000", "multiline": False}),
            }
        }

    RETURN_TYPES = ("IMAGE", "IMAGE", "IMAGE")
    RETURN_NAMES = ("Composited", "Text Only", "Preview")
    FUNCTION = "apply"
    CATEGORY = "Uncruch/TextMotion"

    def apply(self, images, text, motion, strength, font, font_path_override, font_size, color_preset, custom_color,
              position_x, position_y, align, letter_spacing, start_frame,
              shadow, shadow_color, shadow_opacity, shadow_angle,
              shadow_distance, shadow_blur, outline_width, outline_color):
        if torch is None:
            raise RuntimeError("torch が読み込めませんでした（ComfyUI内で実行してください）")
        # v1.10.3：実行前チェック。大きすぎる動画は、処理の途中で
        # メモリ不足の英語エラーになる前に、ここで止める。
        _mem_msg = _memory_error_message(
            images.shape[0], images.shape[1], images.shape[2],
            _available_memory_bytes())
        if _mem_msg is not None:
            raise RuntimeError(_mem_msg)
        # v1.7：項目名からパターンと向きを取り出す。
        pattern, direction = parse_motion(motion)
        preset = dict(load_preset(pattern))
        # v1.7：遅れ・長さ・跳ねはパターンの設計値で固定。
        # 距離だけは「強さ」で切り替える。行き過ぎの倍率は 1.0 で固定。
        delay_frames = int(preset.get("delay_frames", 6))
        duration_frames = int(preset.get("duration_frames", 12))
        start_distance = strength_distance(pattern, strength, preset)
        bounce = bool(preset.get("bounce", {}).get("enabled_default", False))
        overshoot = 1.0
        # 向きの切替：利用者の選択を、動きの軸（縦／横）と符号へ変換する。
        # 下から＝縦・+1／上から＝縦・-1／右から＝横・+1／左から＝横・-1。
        # TRACK-IN は横の動き専用で、track_displacement() 側で向きを使う。
        _dir_map = {"from below": ("y", 1), "from above": ("y", -1),
                    "from right": ("x", 1), "from left": ("x", -1)}
        axis, sign = _dir_map.get(direction, ("y", 1))
        preset["axis"] = axis
        preset["sign"] = sign
        preset["direction"] = sign
        font_path = font_path_override.strip() or _FONT_MAP.get(font, "")
        if not font_path or not os.path.isfile(font_path):
            raise RuntimeError(
                "フォントが見つかりません。fonts フォルダに .ttf/.otf を置くか、"
                "font_path_override にフォントファイルの場所を指定してください。")

        # v1.10.3：入力の変換を1フレーム単位にする。動画全体を float32 のまま
        # 255 倍すると、入力と同じ大きさのコピーが2つできてメモリが溢れる
        # （22秒・FullHDで 14.6GiB の確保に失敗した実例あり）。
        # 1フレームずつ変換すれば、余分に要るのは1フレーム分だけ。
        # 出力も uint8 で溜め、最後に float32 へ変換する（描画結果は同じ）。
        total, height, width = images.shape[0], images.shape[1], images.shape[2]
        color_rgb = resolve_color(color_preset, custom_color)
        outline_rgb = parse_color(outline_color, (0, 0, 0))
        shadow_rgb = parse_color(shadow_color, (0, 0, 0))

        out_frames = []
        layer_frames = []
        preview_frames = []
        preview_bg = Image.new("RGBA", (width, height), (128, 128, 128, 255))
        for f in range(total):
            frame_u8 = (images[f].detach().cpu().numpy() * 255.0).clip(0, 255).astype(np.uint8)
            base = Image.fromarray(frame_u8[:, :, :3], "RGB").convert("RGBA")
            layer = render_text_layer(
                width, height, f, text, font_path, font_size, color_rgb,
                position_x, position_y, align, letter_spacing, start_frame,
                delay_frames, duration_frames, start_distance, overshoot,
                preset, bounce, shadow, shadow_rgb, shadow_opacity,
                shadow_angle, shadow_distance, shadow_blur,
                outline_width, outline_rgb, direction_name=direction)
            comp = Image.alpha_composite(base, layer).convert("RGB")
            out_frames.append(np.asarray(comp))
            layer_frames.append(np.asarray(layer))
            preview = Image.alpha_composite(preview_bg, layer).convert("RGB")
            preview_frames.append(np.asarray(preview))

        return (torch.from_numpy(np.stack(out_frames)).float() / 255.0,
                torch.from_numpy(np.stack(layer_frames)).float() / 255.0,
                torch.from_numpy(np.stack(preview_frames)).float() / 255.0)


NODE_CLASS_MAPPINGS = {
    "TextMotionComposite": TextMotionComposite,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "TextMotionComposite": "Text Motion Composite",
}
